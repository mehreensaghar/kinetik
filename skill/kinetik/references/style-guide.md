# Style guide: editing like a motion designer

## Rules that hold for every reel

- **The first frame sells it.** State the surprising thing in the first 1–2 s, at 150 px or more. People decide in about 3 s.
- **One idea per scene.** If a scene needs two sentences on screen, it is two scenes.
- **Highlight, don't transcribe.** Animation scenes show the 1–5 key words, not the whole line. Presenter scenes have captions for the full line and *big* words for the key points.
- **Size is hierarchy.** Hero word 150–240 px, support 80–110 px, labels 38–60 px. Nothing under 44 px except UI labels.
- **One accent colour carries meaning.** Accent = the key word or number. A second colour for shapes and transitions only.
- **Something always moves**, but only one thing at a time takes focus. Hold the finished state for at least 0.6 s before the next change, 1 s at the end.
- **Motion has weight.** Things overshoot and settle; nothing moves at constant speed except backgrounds and slow camera push.
- **Type to the voice.** Every layer is cued to a spoken word. Key words land a frame before they are heard (the build does this).
- **Vary the grammar.** Alternate entrances, positions and transitions. Slams and punch-zooms: two or three per reel.
- **Real things beat icons.** A cutout of a real object is better than a flat icon; one big cutout is better than five small ones.
- **Numbers are earned.** Count up, glow, and hold. Never invent a figure: every number on screen comes from the user or a source they accept.
- **Sound is half the edit.** Voice on top, effects quiet and on the motion, music under.

## Recipes from the user's reference reels

**Kinetic grid explainer** (theme `paper-grid`). Light grid paper, dark gradient edges top and bottom. A grotesk word ("Your Brain") with a big italic serif word under it ("Makes over"). A real cutout (the brain) in a dotted ring that draws itself, floating. A huge glowing orange counter (31,215 → 35,000) that ticks up. Italic serif phrases stacked ("decisions every single…"). Scene changes hidden by large soft purple/green shapes sweeping across (`shapes`). Layout: title top third, object centre, number below.

**Paper cut-out collage** (theme `collage`). Black-and-white halftone cutouts with rough white torn margins, layered (a figure, mouths, a clapperboard), on a dark or flat colour sheet. Torn paper slab with a numbered title in an old serif ("03. PAPER CUT-OUT") and a small italic line. Motion on twos: pieces slide, hinge, drop and boil (`wobble`). Transitions: `tear`, `dots`. Use `--edge torn --treat halftone` or `bw` for every picture; mix sizes; let pieces overlap the frame edge.

**Talking head with kinetic words** (theme `studio`, presenter). Person cut out on a solid orange disc, words arranged around the disc appearing as spoken (`circletext`), head breaking out of the disc (`popout`). Elsewhere: big word *behind* the person (presenter, text, presenter cutout), white captions with a soft shadow, key caption words in the accent italic. Cut every pause over about 0.5 s. A text burst or overlay of busy UI text on the key line ("premieres auto captions").

**Object with UI callouts** (any theme). One hero object (product, food, gadget) centre, cut out with `--edge sticker`. Callout pills pop out from dots on its parts one at a time, on the words that name them. Slow push in. Good for product features and "what's inside".

## Pacing defaults

20–35 s total. Scenes 1.5–4 s. A new visual event at least every 2.5 s (the build warns). Caption chunks of up to three words.
