# The library

All animation is in `engine/presets.js` and the looks are in `engine/themes.js`. To add one, add a line in the same shape there; `build.py` reads the names from those files, so a new preset is usable at once.

## Text entrances (`in` on text)

| name | feel | use for |
|---|---|---|
| `blur-words` (default) | words drift up out of focus | most lines; calm and premium |
| `blur-letters` | letters sharpen one by one | small connecting words ("about", "later") |
| `mask-up` | words rise from behind a line | second line of a title, lists |
| `pop` | words bounce in | punchy, playful lines |
| `slam` | huge to normal with a hit and shake | the one verb or claim per scene. Sparingly |
| `typewriter` | letters appear one at a time | names, quotes, receipts, collage slips |
| `elastic` | letters stretch and settle | fun single words |
| `ransom` | each letter on its own paper scrap | collage hero word or year |
| `none` | already there | text that must sit through a transition |

## Item entrances (`in` on image, clip, shape, counter, presenter)

`pop` (default) · `drop` (falls and bounces) · `slide-left` / `slide-right` (overshoot) · `rise` (from below) · `spin` · `blur` (out of focus) · `stamp` (slaps down) · `flip` (card turn) · `hinge` (swings on a pin, collage) · `none`.

## Holds (`hold`, while on screen)

`float` (default for pictures) · `breathe` (slow scale) · `wobble` (paper boil, default in collage) · `spin` · `grow` · `none`.

## Exits (`out`, with `until`)

`blur` (default) · `fade` · `pop` · `fly-up` · `fall` · `fly-left` · `fly-right` · `none`.

## Transitions (`transition` on the incoming scene)

| name | how it hides the cut | best with |
|---|---|---|
| `cut` | none | presenter jump cuts, beat drops |
| `shapes` | big soft colour blobs sweep across the lens | topic change in clean styles (the purple/orange blobs in the reference reel) |
| `whip` | fast blurred pan | energetic "and then" |
| `zoom` | punch into the old scene, new one settles | going deeper on a point |
| `push` | new scene pushes up from below | lists, next item |
| `iris` | circle opens from a point (`x`,`y`) | reveal from an object |
| `tear` | a torn paper strip drags up | collage and paper styles |
| `dots` | halftone dots grow into the new scene | print and collage |
| `flash` | white flash | reveal, before/after |
| `blur` | defocus and refocus | calm, time passing |

`dur` overrides the length. No transition three times in a row.

## Themes

| theme | look | from the references |
|---|---|---|
| `paper-grid` | light grid paper, dark lens edges, bold grotesk + italic serif, glowing orange numbers, purple/green shapes | the "Your Brain makes over 35,000 decisions" kinetic reel |
| `collage` | charcoal dotted table, halftone and torn cutouts, paper slabs, ransom letters, stop-motion timing | the "Paper cut-out" trend reel |
| `studio` | warm grid wall, black grotesk, one orange accent, white shadowed captions on footage | the talking-head reel with words around the person |
| `night` | near-black, condensed type, neon accent | tech, bold claims |

Override any colour or font in `meta.themeOverrides`: `ink`, `bg`, `accent`, `accent2`, `accent3`, `mark`, `paper`, `chip`, `chipink`, `sans`, `serif`, `edge`, `grain`. A brand's colours go here.

## Fonts (all OFL, free for commercial use)

Inter Tight (sans), Playfair Display (italic serif), Instrument Serif, Anton (condensed), Archivo Black, IM Fell English (old print), Space Mono, Caveat Brush (hand). Any `.ttf/.otf/.woff2` dropped in `<proj>/fonts/` is usable by its file name, e.g. `"font": "BrandSans-Bold"`. Only use fonts the user owns or that are free to use.

## Sound

`finish.py` makes every effect in code (no sample files, nothing to license): `soft` (text in), `pop`, `whoosh` (slides, transitions), `thud` (drops, slams, punches), `tick` (counter lands), `type`, `paper` (tear), `flash`. They fire on the animation's own events and thin themselves out so they never pile up. Music is the user's file (`--music`), ducked under the voice.
