"""Cut the AI clips to the shot list and join them into one exact-length 1080x1920 30fps base video.

usage: python3 cut_segments.py <project>/shots.json
shots.json "shots": [{"start": 0, "end": 3.4, "clip": "clips/c01.mp4", "clip_start": 0.3, "fit": "auto", "push": 0.06}, ...]
  fit  "auto" (default): trim if the clip is long enough, otherwise slow it down to fill the slot
       "speed": always stretch/squeeze the whole clip (from clip_start) to the slot
  push optional slow zoom-in amount (0.04-0.1) for extra camera motion
  color: "black" instead of clip makes a black slot (e.g. under a full-screen card)
Gaps between shots are filled by holding the previous shot. Output: <project>/base.mp4
"""
import json, os, subprocess, sys

cfg_path = sys.argv[1]; proj = os.path.dirname(os.path.abspath(cfg_path)); cfg = json.load(open(cfg_path))
FPS = 30; total = cfg["duration"]; shots = sorted(cfg["shots"], key=lambda s: s["start"])
segdir = os.path.join(proj, "seg"); os.makedirs(segdir, exist_ok=True)

def probe(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

parts = []
for i, s in enumerate(shots):
    end = shots[i + 1]["start"] if i + 1 < len(shots) else total   # fill to the next shot (no gaps)
    n = round(end * FPS) - round(s["start"] * FPS)
    if n <= 0: continue
    need = n / FPS; out = os.path.join(segdir, f"s{i:02d}.mp4")
    base_vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
    if s.get("color") == "black" or not s.get("clip"):
        cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s=1080x1920:r={FPS}", "-frames:v", str(n)]
    else:
        src = os.path.join(proj, s["clip"]); cs = s.get("clip_start", 0); avail = probe(src) - cs
        fit = s.get("fit", "auto"); factor = need / avail if (fit == "speed" or (fit == "auto" and avail < need)) else 1.0
        vf = f"setpts={factor:.5f}*(PTS-STARTPTS),fps={FPS},{base_vf}"
        if s.get("push"):
            p = float(s["push"]); vf += f",scale=iw*1.12:ih*1.12,zoompan=z='1+{p}*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS}"
        cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ss", str(cs), "-i", src, "-an", "-vf", vf, "-frames:v", str(n)]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS), out]
    subprocess.run(cmd, check=True)
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip() or 0)
    if got < n:   # clip ended early: hold its last frame
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", out, "-vf", f"tpad=stop_mode=clone:stop={n - got}", "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], check=True)
        os.replace(out + ".tmp.mp4", out)
    parts.append(out); print(f"s{i:02d} {s['start']:6.2f}-{end:6.2f}  {s.get('clip', 'black')}  frames {n}")

if shots and shots[0]["start"] > 0: raise SystemExit("first shot must start at 0")
lst = os.path.join(segdir, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(proj, "base.mp4")], check=True)
print("base ->", os.path.join(proj, "base.mp4"), f"{probe(os.path.join(proj, 'base.mp4')):.2f}s")
