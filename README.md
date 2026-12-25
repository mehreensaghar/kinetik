<p align="center">
  <img src="docs/media/banner.svg" alt="Kinetik: idea in, motion-graphics reel out" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-F29A12?style=flat-square">
  <img src="https://img.shields.io/badge/Claude-skill-4A16A6?style=flat-square">
  <img src="https://img.shields.io/badge/format-9%3A16%20·%201080×1920-111214?style=flat-square">
  <img src="https://img.shields.io/badge/runs-offline-C8FF3E?style=flat-square&labelColor=111214">
</p>

<h3 align="center"><i>An editor's brain, packaged as a Claude skill.</i></h3>

<p align="center">
Give it an idea and a direction, or your raw talking-head clips.<br>
Kinetik splits the story into beats, picks the words that matter, writes the scenes, voices them,<br>
finds and cuts out the pictures, animates everything, and hands back a finished <b>MP4</b>.
</p>

<p align="center"><a href="#quick-start"><b>Install</b></a> · <a href="#made-with-kinetik"><b>Samples</b></a> · <a href="#how-it-works"><b>How it works</b></a> · <a href="#the-library"><b>Library</b></a></p>

```bash
npx skills add mehreensaghar/kinetik
```

---

## Made with Kinetik

<table>
<tr>
<td align="center" width="25%"><a href="samples/diet-soda-side-effects.mp4"><img src="docs/media/diet-soda-side-effects.gif" width="100%"></a><br><b>Diet soda side effects</b><br><sub>34 s · animation · made end-to-end in a separate Claude chat with Kinetik v1</sub></td>
<td align="center" width="25%"><a href="samples/space-coffee.mp4"><img src="docs/media/space-coffee.gif" width="100%"></a><br><b>Coffee in space</b><br><sub>18 s · animation · style deck in action: 6 scenes, 6 layouts</sub></td>
<td align="center" width="25%"><a href="samples/coffee-caffeine.mp4"><img src="docs/media/coffee-caffeine.gif" width="100%"></a><br><b>Caffeine half-life</b><br><sub>13 s · animation · counters, callouts, physics pile</sub></td>
<td align="center" width="25%"><a href="samples/presenter-captions.mp4"><img src="docs/media/presenter-captions.gif" width="100%"></a><br><b>Presenter mode</b><br><sub>5 s · footage · word behind the head, orbit captions</sub></td>
</tr>
</table>

<sub>Click a preview for the full MP4 with sound. The three test reels use public-domain sample photos.</sub>

---

## Quick start

1. Install it.
   - **Claude app:** download [`kinetik-v1.0.0.skill`](https://github.com/mehreensaghar/kinetik/raw/main/releases/kinetik-v1.0.0.skill) and upload it under **Customize > Skills**.
   - **Claude Code:** run `npx skills add mehreensaghar/kinetik -g -a claude-code`.
2. Ask: *"Make a 30 second reel on why diet soda isn't as harmless as it looks. Punchy, grid style."* or attach your clips: *"Edit this into a reel with captions and a word behind my head."*
3. On first run it installs its tools into `~/.reel-editor` (about 600 MB of free models, fetched once).

Manual use:

```bash
python skill/kinetik/scripts/setup.py
python skill/kinetik/scripts/new_project.py my-reel
python skill/kinetik/scripts/plan.py my-reel --scenes 7
# write my-reel/reel.json (see skill/kinetik/references/reel-format.md)
python skill/kinetik/scripts/voice.py  my-reel
python skill/kinetik/scripts/build.py  my-reel
python skill/kinetik/scripts/render.py my-reel --auto   # contact sheet first
python skill/kinetik/scripts/render.py my-reel
python skill/kinetik/scripts/finish.py my-reel --music track.mp3
```

Needs Python 3.11+, Node/npm and FFmpeg.

## How it works

<p align="center"><img src="docs/media/pipeline.svg" alt="Intake, Plan, Style deck, Assets, Cutouts, Voice, Animate, Check, Render" width="100%"></p>

| | Step | What happens |
|:-:|---|---|
| **01** | **Intake** | Reads the idea, direction, footage and any *must-use* images or GIFs. Asks one batch of questions only for what's missing. |
| **02** | **Plan** | Chunks the script into one-idea beats (1.5–4 s), picks the 1–3 key words per beat, puts the most surprising line first as the hook. You approve a scene table before anything is made. |
| **03** | **Style deck** | `plan.py` deals a theme, accent colours and, per scene, a layout, text entrance, picture entrance, transition, camera move and frame from a random seed. Same prompt twice, two different reels. |
| **04** | **Assets** | One new picture per beat: the object, what's inside it, the effect, a comparison, a real scene. Free-licence sources only; every file is logged with its licence. |
| **05** | **Cutouts** | Background removal, then a treatment: clean, sticker rim, torn paper, scissor cut, halftone, duotone or poster. Warns about halos, cut edges and low resolution. |
| **06** | **Voice** | Offline voice (Kokoro), ElevenLabs or your own recording. Every word gets a timestamp, so animation lands *on* the word. |
| **07** | **Animate** | One paused GSAP timeline in a headless browser: kinetic type, counters, bar charts, callouts, self-drawing lines, words orbiting a person, Rapier physics for falling piles. |
| **08** | **Check** | Builds a contact sheet of stills and audits every frame: text off-screen, under the app's buttons, overlapping, too small, too slow, scenes repeating each other. It fixes, then renders. |
| **09** | **Render** | Frame-exact H.264 MP4, voice levelled to −14 LUFS, sound effects synthesised on the animation's own events, music ducked, captions `.srt`, cover image. Optional CapCut pack. |

<p align="center"><img src="docs/media/storyboard-space.jpg" alt="Contact sheet the skill checks before rendering" width="100%"><br><sub><i>The contact sheet Kinetik reviews before every render.</i></sub></p>

---

## Two modes, mixed freely

**Animation**: no camera. Voiceover, kinetic text and cutouts on a styled backdrop.
**Presenter**: your own footage. Pauses cut, captions popped, a giant word *behind* your head, you on a colour disc with the sentence orbiting you, cutouts sliding in on cue.

## The library

| | |
|---|---|
| **Themes** | `paper-grid` · `collage` · `studio` · `night` (+ 3–4 accent variants each, or your brand colours) |
| **Layouts** | hero-center · zoom-detail · split-compare · stack-list · number-hero · full-photo · photo-card · callout-object · word-wall · orbit · pile · timeline · chart · diagonal · circle-crop · 8 presenter layouts |
| **Text in** | blur-words · blur-letters · mask-up · pop · slam · typewriter · elastic · ransom |
| **Pictures in** | pop · drop · slide · rise · spin · blur · stamp · flip · hinge |
| **Transitions** | shapes · whip · zoom · push · iris · tear · dots · flash · blur · cut |
| **Frames** | cutout · polaroid · card · circle · tape |
| **Fonts** | Inter Tight, Playfair Display, Instrument Serif, Anton, Archivo Black, IM Fell English, Space Mono, Caveat Brush (all OFL), plus any font you drop in |

## The editor's rules it follows

> The first frame sells it · one idea per scene · highlight, don't transcribe · size is hierarchy · one accent colour carries meaning · something always moves, one thing takes focus · type lands on the spoken word · never repeat a layout back to back · real things beat icons · numbers are never invented · sound is half the edit

---

## Repo

```
skill/kinetik/        the skill: SKILL.md, engine (HTML/GSAP), scripts, references
releases/             packaged .skill files
samples/              full MP4s
docs/media/           banner, pipeline, previews, storyboards
```

## CapCut

CapCut has no public editing API, so Kinetik doesn't fake one. `capcut_pack.py` exports per-scene clips, separate voice and effects tracks, captions and the cutouts, plus (with `--overlay`) all graphics on a transparent ProRes layer to drop over your own footage.

## More from me

[HumanCV](https://github.com/mehreensaghar/humancv): a Claude skill for tailored, ATS-safe CVs and cover letters that sound human.

## License

Code and text: MIT (see [`LICENSE`](LICENSE)). Third-party tools and models keep their own licences, listed in the credits.

## Credits

Built on GSAP, Rapier, rembg (ISNet / U²-Net), Kokoro, NVIDIA Parakeet via sherpa-onnx, Playwright and FFmpeg. Ideas studied from greensock/gsap-skills, charlie947/motion-graphics-skills, video-shotcraft, lemo-opuscar, Manim, Archify and react-three-rapier. Full list and licences in [`skill/kinetik/references/credits.md`](skill/kinetik/references/credits.md).

<p align="center"><sub>Made by <b>Mehreen Saghar</b> with Claude · v1.0.0 · December 2026</sub></p>
