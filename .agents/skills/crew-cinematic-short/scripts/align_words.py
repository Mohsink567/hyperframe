"""Word + phrase timings from a voiceover and its script, using the real pauses in the audio.

usage: python3 align_words.py voice.mp3 script.txt <project_dir> [--noise -35] [--min 0.15]
writes <project>/phrases.json  [[start, end, "phrase"], ...]
       <project>/words.json    [{"w", "s", "e"}, ...]
Phrases are split at . , ? ! ; : and "...". Each phrase boundary is estimated from phrase length and
snapped to the nearest real pause. Check the printed table against the pauses; for a very fast read,
put hand-checked [[start, end, "phrase"], ...] in <project>/phrases_override.json and re-run.
"""
import json, re, subprocess, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {k: float(v) for k, v in zip(sys.argv[1::2], sys.argv[2::2]) if k.startswith("--")}
voice, script, proj = args[0], args[1], args[2]
noise, dmin = opt.get("--noise", -35.0), opt.get("--min", 0.08)

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice], capture_output=True, text=True).stdout)
log = subprocess.run(["ffmpeg", "-nostdin", "-i", voice, "-af", f"silencedetect=noise={noise}dB:d={dmin}", "-f", "null", "-"], capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
sil = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))
segs, t = [], 0.0
for a, b in sil:
    if a - t > 0.08: segs.append([t, a])
    t = b
if dur - t > 0.08: segs.append([t, dur])

import os
text = re.sub(r"\s+", " ", open(script).read().strip())
override = os.path.join(proj, "phrases_override.json")   # [[start, end, "phrase"], ...] hand-checked timings win
phrases = [p.strip() for p in re.split(r"(?<=[.,?!;:…])\s+|(?<=\.\.\.)\s+", text) if p.strip()]

def weight(p): return len(re.sub(r"[^A-Za-z0-9]", "", p)) + 4
# Snap every phrase boundary to the nearest real pause. Estimate each boundary from the phrase
# lengths (speech is roughly even), then move it to the closest unused silence within reach.
t0, t1 = (segs[0][0], segs[-1][1]) if segs else (0.0, dur)
gaps = [(a, b) for a, b in sil if a > t0 + 0.05 and b < t1 - 0.05]
W = [weight(p) for p in phrases]; tot = sum(W); acc = 0; bounds = []
for w in W[:-1]:
    acc += w; est = t0 + (t1 - t0) * acc / tot
    cand = [g for g in gaps if abs((g[0] + g[1]) / 2 - est) < 1.2 and (not bounds or g[0] > bounds[-1][1])]
    if cand:
        g = min(cand, key=lambda g: abs((g[0] + g[1]) / 2 - est)); bounds.append(g)
    else:
        prev = bounds[-1][1] if bounds else t0; est = max(est, prev + 0.2); bounds.append((est - 0.02, est + 0.02))
edges = [t0] + [x for g in bounds for x in g] + [t1]
segs = [[edges[2 * i], edges[2 * i + 1]] for i in range(len(phrases))]

if os.path.exists(override):
    ov = json.load(open(override)); segs = [[a, b] for a, b, _ in ov]; phrases = [p for _, _, p in ov]
out_p, out_w = [], []
for (a, b), p in zip(segs, phrases):
    out_p.append([round(a, 3), round(b, 3), p])
    ws = p.split(); L = [len(re.sub(r"[^A-Za-z0-9]", "", w)) + 1.5 for w in ws]; tot = sum(L); tt = a + 0.03; span = b - a - 0.03
    for w, l in zip(ws, L):
        d = span * l / tot; out_w.append({"w": w, "s": round(tt, 3), "e": round(tt + d * 0.92, 3)}); tt += d
json.dump(out_p, open(f"{proj}/phrases.json", "w"), indent=0)
json.dump(out_w, open(f"{proj}/words.json", "w"))
print(f"voice {dur:.2f}s · {len(out_p)} phrases · {len(out_w)} words")
for a, b, p in out_p: print(f"{a:6.2f}-{b:6.2f}  {p}")
