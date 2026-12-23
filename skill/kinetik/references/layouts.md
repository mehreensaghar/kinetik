# Scene layouts

A layout is where things sit and what kind of visual carries the beat. `plan.py` deals one per scene so a reel never repeats a layout back to back; write its name in the scene's `layout` field. Coordinates are for 1080 × 1920 (keep text in y 180–1590). Treat them as starting points: nudge for the content, then check the stills.

| layout | composition | good for |
|---|---|---|
| `hero-center` | title top (y 400), one big cutout centre (y 1050, w 600–700), short line under (y 1450). Optional `ring` behind the cutout | introducing the main object |
| `zoom-detail` | cutout so big it runs off the frame (w 1100–1300, y 1150), `callout` on one part, text top (y 380) | "look at this part", strong hooks |
| `split-compare` | two cutouts left/right (x 290 / 790, y 1000, w 420), a label under each (y 1360), "vs" or arrow between, title top | A vs B, before/after, myth/fact |
| `stack-list` | 3 small cutouts down the left (x 250; y 640 / 960 / 1280; w 260), a line of text right of each (x 700, align left, size 64–80), each on its own word | lists, steps, ingredients, reasons |
| `number-hero` | `counter` centre (y 820, size 220+), small cutout peeking from a corner (x 860, y 1250, rotate 12), line under the number | stats, prices, times |
| `full-photo` | photo as `background: image` (+ `bgAsset`), dark lens edges, text in a `slab` low (y 1300) | places, scale, mood, real scenes |
| `photo-card` | photo with `frame: polaroid` tilted (x 460, y 900, rotate −6, w 640), hand-drawn arrow (`draw`) to a word (y 1450) | evidence, a real example, "this one" |
| `callout-object` | object centre (sticker edge), 2–3 `callout`s popping on the words that name the parts | features, anatomy, "what's inside" |
| `word-wall` | type only: three lines of very different sizes (220 / 90 / 150), one `==marker==`, one small cutout popping in a corner | the takeaway, a quote, a punchline |
| `orbit` | cutout centre with `ring`, `circletext` of the key phrase around it | one object with many associations |
| `pile` | several cutouts and word pills fall and stack in the lower half, title top | "too much", collections, endings |
| `timeline` | a drawn line across (y 1000), 3 small cutouts above points x 200 / 540 / 880, labels below, each on its word | history, sequences, "over time" |
| `chart` | `bars` (y 1150) with a cutout perched on the hero bar or beside the title | comparisons with real numbers |
| `diagonal` | big cutout bottom-left (x 330, y 1250, w 760, rotate −10, part off-frame), text top-right (x 700, align right) | energy, motion, "it hits you" |
| `circle-crop` | person or photo with `frame: circle` (w 560, y 900) on a `shape` disc, name or label under, small cutouts orbiting | people the user supplied, profiles, "meet …" |

## Picture treatments

`frame` on an image layer: `none` (cutout, default) · `polaroid` (white border, thick bottom, shadow) · `card` (rounded corners, shadow) · `circle` (round crop) · `tape` (photo with tape strips, collage). Cutouts (no frame) suit objects; frames suit photos of scenes, places, screenshots and people, which don't cut out well.

## Picking pictures

Every beat should show something new. For each scene list the concrete nouns in the voice line and the thing that would *prove* it, then pick 1–3 pictures:
- the main object (the can, the cup)
- what it does or contains (a molecule, a brain, sugar cubes, a tooth)
- the consequence or comparison (a clock, a scale, a bed, a person tired)
- a real-world scene for context (an office, a fridge, a shop shelf), framed rather than cut out

A 30 s reel normally has 6–12 different pictures. The main object can come back once or twice (it ties the reel together), but not in every scene.

## Presenter layouts

| layout | composition |
|---|---|
| `full-frame-captions` | footage full frame, captions only, one key word as a big `text` (size 150+) high up on its word |
| `full-frame-big-word` | footage full frame, one huge word or number (`fit` 960) on the beat, `punch` on it |
| `words-behind` | presenter, then a giant word (`fit` 960, y 300–420), then presenter `cutout: true`, so the word sits behind the head |
| `disc-orbit` | grid or colour backdrop, `shape` disc, `circletext` of the line, presenter cutout with `popout` |
| `side-cutouts` | footage full frame, 1–2 cutouts slide in at the sides on their words (x 180 / 900, w 300), captions low |
| `split-frame` | presenter in a `fit: cover` window top half (h 960, y 480), animation in the bottom half (pictures, counter, bars) |
| `zoom-punch-word` | footage with `camera: pull` and `punch` on the key word, a `slab` text stamp across the middle |
| `insert-animation` | a full animation scene (any layout above) cut in while the voice carries on: `src` for the sound, `presenter` layer left out |
