# Style guide - why the reference works and how we copy it

## What the reference video does (Ayushpedia "delimitation" Short, 2:32)

1. **One world, many metaphors.** Everything happens on a single warm tabletop world: a parliament of tiny green seats, a relief map, a brass scale, a brass date counter, glass measuring cylinders. The same props come back again and again, so the video feels like one designed piece instead of random clips.
2. **Data you can touch.** Population = rising pillars on the map. Seats = rows of tiny chairs. Unfair weight = a scale tipping. Frozen rule = a lock / a counter stuck at "1971". The viewer _sees_ the idea before reading it.
3. **Cinematic camera, real light.** Slow push-ins, low gliding moves across the table, shallow depth of field (tilt-shift), warm key light, dust in the air. Shots are short (2-4 s) and almost every cut lands on a new phrase.
4. **Minimal, loud typography.**
   - Headline: condensed heavy sans (Anton), white, ALL CAPS, top third. One keyword or number: `DELIMITATION`, `147 CR`, `THE LOCK`.
   - Tag: a solid red box under it with the punchline or change: `543 → 816`, `SEATS SAFE`, `TAMIL NADU -7`.
   - Sub: small mono caps on a dark bar: `1 MP = 25 LAKH PEOPLE`, `POPULATION · 1971 → 2026`.
   - Numbers count up/down on screen. Small handle watermark at the very top.
   - No word-by-word captions, no emoji spam, no pill clutter.
5. **Story structure.** Hook question → the rule → how it started → why it changed → who wins / who loses → the real stakes → a question back to the viewer.
6. **Sound.** A steady low music bed, soft whooshes on transitions, no cartoon SFX.

## Why the earlier Crew videos felt flat

| Earlier Crew videos                                           | Reference                                                 |
| ------------------------------------------------------------- | --------------------------------------------------------- |
| Flat vector / stick figures, no light or depth                | Photoreal miniature world, real light, depth of field     |
| Lots of text at once (word captions + 3-4 pills + checklists) | 1 keyword + 1 tag + 1 small sub, max                      |
| Diagram feels like a lesson                                   | Objects feel like a story (things move, tip, glow, break) |
| Characters carry the scene (and look generic)                 | Props carry the scene; no faces to look "off"             |
| Many small SFX                                                | Music bed + soft transition whooshes                      |

## Crew world bible (use for every video)

- **Set:** a detailed miniature cutaway model of a cozy two-story Midwestern house (blue-gray siding, white trim, red front door, snowy roof) standing on a warm walnut workbench in a dim workshop; brass tools, a thermostat dial, copper pipes, measuring glass, a small brass scale nearby.
- **Light:** warm tungsten key light from one side, cool blue moonlight from the window, soft volumetric haze, floating dust; shallow depth of field.
- **Physical metaphors:** warm air = glowing amber light particles; cold air = icy blue mist with tiny frost crystals; water = clear glossy droplets; money = small gold coins; mold = dark velvety specks; heat loss = amber glow leaking through cracks.
- **Palette:** walnut brown, brass gold, deep navy shadows, amber warmth, icy blue cold, Crew red accent.
- **Never:** cartoon faces, readable text or logos in the clip, real people's faces, plastic toy look.

## Text system (build_overlay.py implements this)

- `headline` - Anton, 150 px (auto-shrinks for long words), white, top third (`pos: "top"`) or centre (`"mid"`).
- `tag` - red `#D7261E` box, Anton 96 px white. Use for the change / the number / the verdict.
- `sub` - JetBrains Mono bold 34 px, letter-spaced, on a dark bar.
- `count` - animate a number inside the tag or headline: `{"from": 0, "to": 250, "fmt": "{:.0f} GAL/DAY", "field": "tag"}`.
- Keep a text card on screen ≥ 1.2 s. Hold the same headline across several shots by giving it one long start/end and changing only the tag.
- `flash: true` gives a white flash on hard reveals (use 2-4 times per video).

## Pacing rules

- Shot length 1.5-4 s; change the visual at every sentence.
- First 2 s: the strongest image + the hook headline.
- Put the "turn" (But... / Here's the catch) on a hard cut with a flash.
- End with a question shot before the follow card.

## Sound rules

- Voice is king; music bed ~20 dB below the voice.
- SFX only on: the hook, big reveals, the fix, the follow card. 6-12 total.
- Kinds in mix_audio.py: whoosh, swoosh, hit, pop, tick, chime, riser, shimmer, thud.
