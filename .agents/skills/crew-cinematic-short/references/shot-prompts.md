# Shot prompts for AI video (Veo / Kling / Grok / Sora)

Generate every clip vertical 9:16, 5-8 s, highest quality. Paste the **World Bible** first in every prompt, then the shot line. Add the negative line where the tool allows one.

## World Bible (start of every prompt)

```
Cinematic macro photography of a detailed miniature diorama, tilt-shift, shallow depth of field, photoreal materials. A miniature cutaway model of a cozy two-story Midwestern house (blue-gray siding, white trim, red front door, snow on the roof) stands on a warm walnut workbench in a dim workshop with brass tools, copper pipes and a small brass thermostat dial nearby. Warm tungsten key light from the left, cool blue moonlight from a window on the right, soft volumetric haze and floating dust. Warm air is shown as glowing amber light particles, cold air as icy blue mist with tiny frost crystals. Slow, smooth camera move. Vertical 9:16.
```

## Negative (where supported)

```
no text, no letters, no numbers, no logos, no watermark, no people, no faces, no cartoon, no plastic toy look, no warped geometry, no flicker
```

## Shot types (pick one per shot, write the specific action)

| Type                 | Template line to add after the World Bible                                                                                  |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Establishing push-in | `Slow push-in from across the workbench toward the miniature house; snow drifts past the window.`                           |
| Macro reveal         | `Extreme close-up macro of [OBJECT] on the model; camera slowly glides past it, background soft bokeh.`                     |
| Cutaway peel         | `The front wall of the miniature house slides open like a dollhouse, revealing the attic, living room and basement inside.` |
| Flow / leak          | `Glowing amber particles rise through the rooms and escape through [GAP], streaming into the cold attic.`                   |
| Cold intrusion       | `Icy blue mist with frost crystals creeps in through [GAP], frosting the nearby surfaces.`                                  |
| Data as objects      | `[N] tiny [OBJECTS] rise up from the tabletop in neat rows / stack into a tower / slide onto a brass scale that tips.`      |
| Transformation       | `[PROBLEM] slowly reverses: the gap is sealed with a neat bead of white caulk and the glow stops; warm light settles.`      |
| Hero object          | `A brass thermostat dial / a frosted copper pipe / a brass scale rotates slowly in a pool of warm light.`                   |
| Ending               | `Slow pull-back from the cozy, warm, glowing miniature house to the whole workbench; snow falls outside the window.`        |

## Example: "Window film won't fix your drafts"

| Clip | Voice                                          | Shot line                                                                                                                                              |
| ---- | ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| c01  | Everyone's buying window kits right now.       | Macro of the miniature living-room window: a tiny sheet of clear film is pulled tight over it and shrinks with a shimmer of warm air.                  |
| c02  | And they help... a little.                     | Close-up of the brass thermostat dial; the needle nudges up only a hair.                                                                               |
| c03  | But the biggest leaks aren't the windows.      | Cutaway peel: the front wall slides open revealing all three floors.                                                                                   |
| c04  | Warm air rises and slips out up top.           | Amber particles rise through the rooms toward the attic.                                                                                               |
| c05  | Attic hatch. Recessed lights. Pipes and wires. | Macro glide across the attic floor: amber light streams out of the hatch edge, around a tiny ceiling light and through a pipe hole, one after another. |
| c06  | Cold air gets pulled in down low.              | Icy blue mist pours in at the base of the house and under the red front door.                                                                          |
| c07  | Rim joist. Outlets. Gaps under doors.          | Macro of the basement rim joist: blue mist and frost crystals creep through the seam.                                                                  |
| c08  | So seal it all.                                | Tiny caulk bead runs along the seams; foam fills the rim joist; each glow switches off.                                                                |
| c09  | Then the window film finally makes sense.      | The whole model glows warm and still; the window film catches a soft highlight.                                                                        |
| c10  | Follow Crew for more.                          | Slow pull-back to the full workbench, snow outside the window.                                                                                         |

## Tips

- Generate 2 takes of the important shots and pick the best.
- If a tool adds text or faces, regenerate rather than cover it.
- Use a still from c01 as the reference image for later clips (image-to-video / "ingredients") to keep the house identical.
