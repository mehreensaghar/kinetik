# reel.json

```json
{
 "meta": {"title": "…", "seed": 41721, "allowRepeat": false, "mode": "animation|presenter|mixed", "theme": "paper-grid|collage|studio|night",
          "themeOverrides": {"accent": "#hex", "sans": "Font Name"}, "width": 1080, "height": 1920, "fps": 30,
          "voice": "af_heart", "speed": 1.05, "lang": "en", "cover_at": 1.2},
 "must_use": ["assets/user/logo.png", "assets/clips/spin"],
 "captions": {"style": "none|pop|karaoke|box", "y": 1430, "size": 84, "emph": ["hours"], "max": 3},
 "scenes": [ … ]
}
```

Frame is 1080 × 1920. Keep text between y 180 and y 1590 and 30 px from the sides (the app's own buttons sit outside); the build's layout check enforces this.

## Scene

| field | meaning |
|---|---|
| `id` | short unique name |
| `layout` | the layout name from the style deck (`references/layouts.md`); neighbouring scenes must differ |
| `say` | voiceover text (animation). In presenter scenes: the correct spelling of what is said, used for captions |
| `say_as` | what the voice reads instead, for pronunciation |
| `src` | `[from, to]` seconds of ingested footage (presenter) |
| `dur` | fixed length for a scene with no voice. With `say` it is a minimum |
| `lead`, `pad` | silence before / after the voice line (default .12 / .22, last scene .9) |
| `mute` | drop the footage sound |
| `transition` | `"whip"` or `{"type": "iris", "x": 540, "y": 900, "dur": .7}` into this scene |
| `background` | `grid`, `dots`, `spot`, `rays`, `image` (+ `bgAsset`), `none`; default from theme. `bgColor`, `rayColor` take a hex or `accent`/`accent2`/`accent3`/`ink`/`paper` |
| `camera` | `push` (default), `pull`, `drift`, `none` |
| `punch` | cues for a quick zoom hit, e.g. `["@energy"]`. 2–3 per reel |
| `captions` | `false` to hide captions in this scene; `captionY` moves them |
| `layers` | drawn in order, later on top |

## Cues (`at`, `until`, `punch`)

`0.4` seconds into the scene · `"@word"` when that word starts · `"@word#2"` its second time · `"@word+0.2"` · `"end-0.5"`. Negative numbers start before the scene, so the scene arrives already moving (use `-0.2` on the first layer of every scene after the first). `until` makes a layer leave, with `out`.

## Layer fields every type shares

`x`, `y` (centre, default middle) · `at` · `until` + `out` · `in` (entrance) · `hold` (movement while on screen) · `rotate` (degrees) · `opacity` · `depth` (parallax, 1–3) · `twos` (step animation like stop-motion; on by default in collage) · `sfx` (override the effect sound, or `null`).

## Layer types

**text** `text`, `size` (px, default 110), `fit` (scale the text to exactly this width), `font`, `weight`, `color`, `align`, `lineHeight`, `slab` (torn paper behind; `seed` changes the tear), `glow`, `shadow`. Markup: `*word*` accent colour · `_word_` italic serif · `==two words==` highlighter · `|` new line. Wrap several words in one marker: `_makes you sleepy_`.

**counter** `from`, `to`, `prefix`, `suffix`, `decimals`, `grouping` (thousands commas; off automatically for years), `countDur`, `size`, `color`, `glow`.

**image** `asset`, `w`, `flip`, `frame`: `none` (cutout) · `polaroid` · `card` · `circle` (+`focus`) · `tape`. Cutouts from `assets/cut/` for objects; frames for photos of places, scenes, screenshots and people.

**clip** `name` (from `ingest.py --clip`), `w`, `from`, `rate`, `loop` (default true), `radius`. GIFs keep transparency.

**presenter** the ingested footage, playing in sync with the scene's `src`. `cutout: true` = the person only (needs `--matte`). `w`, `fit: "cover"` + `h` + `focus` for a framed window, `dim` (0–1), `popout: {"r": 360, "y": 880}` makes the head break out of a disc of that radius centred at y (put a `shape` disc behind). Text *behind* the person: presenter, then text, then presenter with `cutout: true`.

**shape** `shape`: `circle` (default), `rect` (+`radius`), `blob`, `star`, `torn` (+`seed`); `w`, `h`, `color`, `blur`.

**ring** dashed circle that draws itself. `w`, `color`, `stroke`, `solid`, `drawDur`.

**circletext** words placed around a circle, each appearing as it is spoken. `text`, `w`, `size`, `startAngle` (−90 = top), `sweep` (degrees, 360 default), `color`, `sync: false` to stagger instead.

**draw** a stroke that draws on. `d` (SVG path) + `viewBox`, or `svg` (a whole inline SVG: every stroked element draws in turn), `w`, `color`, `stroke`, `drawDur`. Good for circles round a word, arrows, underlines, simple icons.

**callout** UI pointer: dot on the point (`x`,`y`), line, label pill at offset `dx`,`dy`. `text`, `size`, `color`.

**bars** `items: [{label, value, hero, color}]`, `max`, `prefix`, `suffix`, `w`, `size`, `barH`, `gap`. Values are typed, never invented.

**pile** things fall and stack with real physics. `items: [{asset, w} | {text, size, color, ink}]`, `w` (width of the box), `floor` (px below the layer's y), `seed`, `sim`, `tumble: true` (let word pills turn over; by default they stay readable).

## Example (one scene)

```json
{"id": "block", "say": "It blocks adenosine, the chemical that makes you feel sleepy.", "transition": "shapes", "camera": "pull",
 "layers": [
  {"type": "image", "asset": "assets/cut/cup.png", "x": 520, "y": 960, "w": 620, "at": -0.25, "in": "slide-left"},
  {"type": "text", "text": "It *blocks*", "y": 390, "size": 170, "at": "@blocks", "in": "slam"},
  {"type": "callout", "text": "adenosine", "x": 600, "y": 860, "dx": 170, "dy": -210, "at": "@adenosine"},
  {"type": "text", "text": "the chemical that|_makes you sleepy_", "y": 1410, "size": 92, "at": "@chemical"}]}
```
