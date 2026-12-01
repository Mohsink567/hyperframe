---
name: crew-cinematic-short
description: Make a cinematic, high-retention vertical Short (1080x1920, 30-90 s) for Crew Restoration & Construction in the "miniature world" style - AI-generated 3D diorama clips of one recurring tabletop world, cut on the voiceover, with bold condensed headlines, red number tags and mono subtitles, a warm film grade and a Crew follow/phone ending. Use when the user wants a Crew video, a Short/Reel/TikTok that looks premium, cinematic or "like the Ayushpedia / Claude-edited reference", or when they send a voiceover plus AI video clips to edit.
---

# Crew cinematic short

The look: every shot is a **real-looking miniature world on a tabletop** (a cutaway model house, a wooden workbench, brass tools, glowing air, frost, water), filmed with slow cinematic camera moves and shallow depth of field. Data and ideas become **physical objects** (warm air = glowing orange beads, cold = blue frost mist, money = coins sliding off a scale, a leak = a glowing crack). Text is **minimal and big**: one keyword or number per shot. No cartoon characters, no word-by-word captions, no clutter.

Read `references/style-guide.md` before planning and `references/shot-prompts.md` before writing clip prompts.

## What you need from the user

1. The **topic** (or let them pick from ideas you propose).
2. The **voiceover** MP3 (they record it in ElevenLabs; never ask for API keys in chat).
3. The **AI clips** they generate from your prompts (Veo / Kling / Grok / Sora), 9:16, 5-8 s each.
4. Optional: Crew logo PNG (put it at `<project>/assets/crew_logo.png`), a music file.

## Workflow

### 1. Script (if they don't have one)

40-60 s, 90-130 words, hook ≤10 words in the first line, one idea per sentence, a turn ("But..."), the fix, then `Follow Crew for more home tips like this.` The phone number is shown on screen only, never spoken. No invented statistics: a number goes on screen only with a source the user gave you.

### 2. Shot list + clip prompts

Cut the script into shots of **1.5-4 s** (a new visual on every sentence, often every phrase). For each shot write one AI-video prompt from the templates in `references/shot-prompts.md`, always starting with the **World Bible** block so every clip looks like the same film. Reuse 2-4 **recurring hero props** across the video (the cutaway house, a thermostat dial, a brass scale, a frost-covered pipe) - repetition is what makes it feel designed. Give the user the prompts numbered `c01, c02...`.

### 3. Voice + timing

If the read has long pauses, tighten them first (keeps natural breaths, cuts dead air):

```bash
python3 <skill>/scripts/tighten_pauses.py <project>/voice_raw.mp3 <project>/voice.wav --max 0.28 --keep 0.22
```

Then point `"voice"` in shots.json at `voice.wav`. When two takes are offered, prefer the more expressive, steadier one (higher loudness range, calmer pace) and tighten its pauses.

### 3b. Timing

```bash
python3 <skill>/scripts/align_words.py <project>/voice.mp3 <project>/script.txt <project>
```

Writes `words.json` and `phrases.json` (start/end of every phrase from the real pauses) and prints a table. Use those times for shot starts - **every cut lands on the first word of a phrase**.

### 4. shots.json

Copy `templates/shots.example.json` to the project and fill it: `shots` (which clip covers which time), `texts` (headline / tag / sub cards with their own start/end), optional `checklist` (numbered steps that build on screen), `end` (follow or call + phone card), `sfx`. Rules in `references/style-guide.md`.

### 5. Build

```bash
python3 <skill>/scripts/cut_segments.py <project>/shots.json          # -> base.mp4 (clips trimmed/fitted to 1080x1920, exact frames)
python3 <skill>/scripts/build_overlay.py <project>/shots.json         # -> overlay/index.html (HyperFrames)
cd <project>/overlay && npx -y hyperframes@0.8.221 lint && npx -y hyperframes@0.8.221 check
npx -y hyperframes@0.8.221 render --format webm -o ../overlay.webm
python3 <skill>/scripts/mix_audio.py <project>/shots.json            # -> mix.wav (voice + soft pad + sparse SFX, -14 LUFS)
bash <skill>/scripts/composite.sh <project>                           # -> final.mp4 (grade, grain, vignette, fade)
```

Then make a contact sheet (`ffmpeg -i final.mp4 -vf "fps=1/1.5,scale=180:-1,tile=8x5" -frames:v 1 sheet.jpg`), look at it, fix and re-render what's wrong, then send the MP4.

## Rendering without shimmer (3D / AI clips)

Edge crawl, flickering fine textures and "breaking" pixels come from aliasing and moving grain. For code-rendered 3D: render at 2x and downscale with lanczos, never stack or overlap faces (offset layers along the surface normal, multi-material boxes for top/underside looks), camera near >= 0.3 with `logarithmicDepthBuffer: true`, polygonOffset on decals, give every texture mipmaps + max anisotropy, avoid thin high-frequency patterns, use soft shadows with a normal bias, and keep `"grain": 0` (the default). For AI clips: regenerate any clip with wobbling geometry instead of covering it.

## Flicker gate (run before every send)

```bash
python3 <skill>/scripts/flicker_check.py <project>/base.mp4      # PASS / FAIL + red heat maps of where pixels flicker
```

If it fails, open the heat maps: stripes on a surface = z-fighting (two faces overlapping, fix the geometry), crawling edges = aliasing (supersample), sparkles = tiny particles (bigger, softer, fewer), a burst of red over the whole frame for a few frames = a fast camera whip with no motion blur (slow the move, or blur just those frames: `ffmpeg -i shot.mp4 -filter_complex "[0]split[a][b];[b]tmix=frames=5:weights='1 2 3 2 1'[m];[a][m]overlay=enable='between(n,F0,F1)'" ...`). Re-render and re-check. Never send a FAIL. Gate `base.mp4` (the 3D footage), not `final.mp4`: intentional flash cards and text swaps in the overlay read as flicker.

## Quality bar (check before sending)

- First frame is already interesting (object + headline), no logo intro.
- A visual change at least every 2-3 s; no shot over 4 s.
- Max **6 words** of on-screen text at once (headline + tag + sub together); no text over the hero object.
- Every cut on a phrase start; text appears with the word it echoes.
- One consistent world: same house, same palette, same light across clips. Reject/regenerate clips that break it (cartoon faces, random text, warped geometry, people's faces).
- Sound: soft pad under the voice, 6-12 SFX total on cuts/reveals only, final -14 LUFS.
- Ending: dim the last shot, FOLLOW CREW + red phone tag (605) 965-2727 + crew3r.com + "We are the crew that cares", music only, ~5 s.
