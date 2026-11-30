"""Word + phrase timings from a voiceover and its script, using the real pauses in the audio.

usage: python3 align_words.py voice.mp3 script.txt <project_dir> [--noise -35] [--min 0.15]
writes <project>/phrases.json  [[start, end, "phrase"], ...]
       <project>/words.json    [{"w", "s", "e"}, ...]
Phrases are split at . , ? ! ; : and "...". If the number of speech segments found in the audio
differs from the number of phrases, the closest gaps are merged/split by length so it still lines up.
"""
import json, re, subprocess, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {k: float(v) for k, v in zip(sys.argv[1::2], sys.argv[2::2]) if k.startswith("--")}
voice, script, proj = args[0], args[1], args[2]
noise, dmin = opt.get("--noise", -35.0), opt.get("--min", 0.15)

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

text = re.sub(r"\s+", " ", open(script).read().strip())
phrases = [p.strip() for p in re.split(r"(?<=[.,?!;:…])\s+|(?<=\.\.\.)\s+", text) if p.strip()]

def weight(p): return len(re.sub(r"[^A-Za-z0-9]", "", p)) + 3
# reconcile counts: merge the shortest gaps (too many segments) or split the longest segment (too few)
while len(segs) > len(phrases):
    gaps = [segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1)]
    i = gaps.index(min(gaps)); segs[i] = [segs[i][0], segs[i + 1][1]]; del segs[i + 1]
while len(segs) < len(phrases):
    i = max(range(len(segs)), key=lambda k: segs[k][1] - segs[k][0]); a, b = segs[i]
    # split proportionally to the phrase weights that would land in it
    j = sum(1 for _ in segs[:i]); wa, wb = weight(phrases[j]), sum(weight(p) for p in phrases[j + 1:j + 2]) or 1
    m = a + (b - a) * wa / (wa + wb); segs[i:i + 1] = [[a, m - 0.02], [m + 0.02, b]]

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
