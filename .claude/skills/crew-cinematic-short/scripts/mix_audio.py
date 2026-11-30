"""Mix voice + music bed + sparse SFX into <project>/mix.wav at -14 LUFS (numpy + ffmpeg only).

usage: python3 mix_audio.py <project>/shots.json
shots.json keys: duration, voice ("voice.mp3"), music (optional file; if missing a soft synth pad is made),
                 music_db (-21 default, relative to the voice), sfx [[t, kind, gain_db], ...]
SFX kinds: whoosh, swoosh, hit, thud, pop, tick, chime, riser, shimmer
"""
import json, os, subprocess, sys
import numpy as np

cfg_path = sys.argv[1]; proj = os.path.dirname(os.path.abspath(cfg_path)); cfg = json.load(open(cfg_path))
SR = 48000; DUR = cfg["duration"]; N = int(DUR * SR); rng = np.random.default_rng(7)

def load(path):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()
def fit(x): y = np.zeros(N, np.float32); y[:min(N, len(x))] = x[:N]; return y
def lp(x, a): # one-pole low-pass, a in (0,1) (scalar or per-sample array): smaller = darker
    x = np.asarray(x, dtype=np.float64); aa = np.broadcast_to(np.asarray(a, dtype=np.float64), x.shape)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += aa[i] * (x[i] - acc); y[i] = acc
    return y.astype(np.float32)
def tt(d): return np.arange(int(d * SR)) / SR
def env(d, at=.005, rel=None, k=6):
    t = tt(d); e = np.minimum(1, t / max(at, 1e-4)); return e * np.exp(-k * t / d) if rel is None else e * np.clip((d - t) / rel, 0, 1)

def sfx(kind):
    if kind in ("whoosh", "swoosh"):
        d = .7 if kind == "whoosh" else .45; t = tt(d); n = rng.uniform(-1, 1, len(t)).astype(np.float32)
        return lp(n, .08) * np.sin(np.pi * t / d) ** 2 * 1.6
    if kind == "hit": t = tt(1.4); return (np.sin(2 * np.pi * (50 + 60 * np.exp(-t * 18)) * t) * np.exp(-t * 4) + lp(rng.uniform(-1, 1, len(t)), .2) * np.exp(-t * 20) * .5)
    if kind == "thud": t = tt(.5); return np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 10)
    if kind == "pop": t = tt(.14); return np.sin(2 * np.pi * (500 + 900 * t / .14) * t) * np.exp(-t * 38) * .7
    if kind == "tick": t = tt(.04); return rng.uniform(-1, 1, len(t)) * np.exp(-t * 160) * .8
    if kind == "chime": t = tt(1.6); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * g for f, k, g in ((1046.5, 3, .5), (1568, 4, .3), (2093, 6, .15)))
    if kind == "riser": t = tt(1.2); n = rng.uniform(-1, 1, len(t)); return lp(n, .05 + .25 * t / 1.2) * (t / 1.2) ** 2 * 1.4
    if kind == "shimmer": t = tt(1.4); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 3) * .12 for f in (1318, 1760, 2349, 2637)) * np.minimum(1, t / .05)
    raise SystemExit(f"unknown sfx kind {kind}")

voice = fit(load(os.path.join(proj, cfg.get("voice", "voice.mp3"))))
mpath = cfg.get("music") and os.path.join(proj, cfg["music"])
if mpath and os.path.exists(mpath):
    music = fit(np.tile(load(mpath), 1 + int(N / max(1, len(load(mpath))))))
else:  # soft warm pad: two slow chords
    t = np.arange(N) / SR; music = np.zeros(N, np.float32)
    for k, notes in enumerate([(220.0, 277.18, 329.63), (196.0, 246.94, 293.66)] * int(DUR / 8 + 1)):
        a, b = k * 4.0, k * 4.0 + 4.6
        if a > DUR: break
        m = (t >= a) & (t < b); tl = t[m] - a; e = np.minimum(1, tl / 1.2) * np.clip((4.6 - tl) / 1.2, 0, 1)
        music[m] += sum(np.sin(2 * np.pi * f * tl) + .3 * np.sin(2 * np.pi * f * 2 * tl) for f in notes) * e * .08
    music = lp(music, .2)
# duck the music under the voice
vel = np.convolve(np.abs(voice), np.ones(SR // 10) / (SR // 10), "same"); duck = 1 - .45 * np.clip(vel / (vel.max() + 1e-9) * 6, 0, 1)
vr = np.sqrt(np.mean(voice[voice != 0] ** 2)) if np.any(voice) else .1; mr = np.sqrt(np.mean(music ** 2)) + 1e-9
music *= vr / mr * 10 ** (cfg.get("music_db", -21) / 20) * duck
fx = np.zeros(N, np.float32)
for at, kind, gdb in cfg.get("sfx", []):
    s = sfx(kind).astype(np.float32); s /= (np.abs(s).max() + 1e-9); i = int(at * SR); j = min(N, i + len(s))
    if i < N: fx[i:j] += s[:j - i] * vr * 3 * 10 ** (gdb / 20)
mix = voice + music + fx
raw = os.path.join(proj, "mix_raw.wav")
subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", raw], input=mix.astype(np.float32).tobytes(), check=True)
subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", raw, "-af", "loudnorm=I=-13.1:TP=-1.5:LRA=9", "-ar", str(SR), "-ac", "2", os.path.join(proj, "mix.wav")], check=True)
os.remove(raw); print("mix ->", os.path.join(proj, "mix.wav"))
