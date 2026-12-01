"""Shorten long pauses in a voiceover so the read feels tight but natural.

usage: python3 tighten_pauses.py in.mp3 out.wav [--max 0.32] [--keep 0.26] [--noise -34]
Every silence longer than --max seconds is cut down to --keep seconds (cut from its middle, with
short fades so there are no clicks). Short breaths are left alone. Prints old -> new length.
"""
import re, subprocess, sys
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {k: float(v) for k, v in zip(sys.argv[1::2], sys.argv[2::2]) if k.startswith("--")}
src, dst = args[0], args[1]; MAX, KEEP, NOISE = opt.get("--max", .32), opt.get("--keep", .26), opt.get("--noise", -34.0)
SR = 48000
raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, dtype=np.float32).copy(); dur = len(x) / SR
log = subprocess.run(["ffmpeg", "-nostdin", "-i", src, "-af", f"silencedetect=noise={NOISE}dB:d={MAX}", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(v) for v in re.findall(r"silence_start: ([0-9.]+)", log)]; en = [float(v) for v in re.findall(r"silence_end: ([0-9.]+)", log)]
cuts = []
for a, b in zip(st, en + [dur] * (len(st) - len(en))):
    if a < 0.05: continue                    # keep the lead-in as is
    if b > dur - 0.05: b = dur
    extra = (b - a) - KEEP
    if extra > 0.02: m = (a + b) / 2; cuts.append((m - extra / 2, m + extra / 2))
out, pos, F = [], 0, int(.012 * SR)
for a, b in cuts:
    i, j = int(a * SR), int(b * SR); seg = x[pos:i].copy()
    if len(seg) > 2 * F: seg[-F:] *= np.linspace(1, 0, F)
    out.append(seg); nxt = x[j:j + F].copy(); pos = j
    if len(nxt) == F: x[j:j + F] = nxt * np.linspace(0, 1, F)
out.append(x[pos:]); y = np.concatenate(out)
subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ar", str(SR), dst], input=y.astype(np.float32).tobytes(), check=True)
print(f"{dur:.2f}s -> {len(y) / SR:.2f}s  ({len(cuts)} pauses tightened)")
