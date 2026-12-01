"""Flicker gate: find pixels that flip bright/dark on consecutive frames (z-fighting, edge aliasing,
sparkling particles). Smooth camera motion does not trigger it. Run it on base.mp4 (before text)
or final.mp4, fix what it finds, re-render, and only send when it passes.

usage: python3 flicker_check.py <video> [out_dir] [--max-avg 0.6] [--max-sec 1.8]
prints the overall score and the 8 worst seconds; writes heat maps (red = flicker) for the worst
moments to out_dir; exits 1 if the average or any one second is over the limit.

Typical causes and fixes for code-rendered 3D:
  - stripes on roofs/walls/panels = z-fighting: two faces almost on top of each other. Never stack
    boxes inside each other; offset layers along the surface normal (>= 0.01), use a multi-material
    box for "top/underside" looks, set camera near >= 0.3 and logarithmicDepthBuffer: true, and give
    decals polygonOffset.
  - crawling edges = aliasing: supersample (render 2x, lanczos down) and keep MSAA on.
  - sparkle = sub-pixel particles/sprites: make them bigger and softer, fewer and dimmer.
  - whole-frame burst for a few frames = fast camera whip without motion blur: slow it, or tmix
    (frames=5, weights 1 2 3 2 1) over just those frames.
  - shimmering textures = high-frequency detail at grazing angles: lower contrast, broader pattern,
    mipmaps + max anisotropy.
"""
import os, subprocess, sys
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {k: float(v) for k, v in zip(sys.argv[1::2], sys.argv[2::2]) if k.startswith("--")}
src = args[0]; outdir = args[1] if len(args) > 1 else os.path.join(os.path.dirname(os.path.abspath(src)), "flicker")
MAX_AVG, MAX_SEC = opt.get("--max-avg", .6), opt.get("--max-sec", 1.8)
W, H = 270, 480
raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", src, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
d1 = f[1:-1] - f[:-2]; d2 = f[2:] - f[1:-1]
alt = (np.sign(d1) != np.sign(d2)) & (np.abs(d1) > 12) & (np.abs(d2) > 12)
score = alt.reshape(len(alt), -1).mean(1) * 100
sec = [(i / 30, float(score[max(0, i - 15):i + 15].mean())) for i in range(15, len(score), 30)]
worst = sorted(sec, key=lambda x: -x[1])
print(f"{len(f)} frames | average flicker {score.mean():.3f}% of pixels/frame (limit {MAX_AVG}) | worst second {worst[0][1]:.3f}% at {worst[0][0]:.1f}s (limit {MAX_SEC})")
for t, s in worst[:8]: print(f"  {t:6.1f}s  {s:.3f}%")
os.makedirs(outdir, exist_ok=True)
for t, s in worst[:6]:
    i = int(t * 30); m = alt[max(0, i - 15):i + 15].mean(0); hm = np.clip(m * 1020, 0, 255).astype(np.uint8)
    base = f[min(i + 1, len(f) - 1)].astype(np.uint8) // 2; rgb = np.stack([np.maximum(base, hm), base, base], -1)
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-i", "-", os.path.join(outdir, f"flicker_{t:05.1f}s.png")], input=rgb.tobytes(), check=True)
ok = score.mean() <= MAX_AVG and worst[0][1] <= MAX_SEC
print("PASS" if ok else "FAIL", "- heat maps (red = flicker) in", outdir)
sys.exit(0 if ok else 1)
