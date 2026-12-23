# Where the ideas and code come from

Everything in this skill was written for it. These projects were studied; the skill uses their ideas (or, where noted, their packages) under their licences.

| source | licence | what was used |
|---|---|---|
| greensock/gsap-skills, GSAP | MIT (skills); GSAP standard no-charge licence | GSAP is the animation engine (installed from npm, not bundled). Timeline-and-seek pattern |
| charlie947/motion-graphics-skills | MIT | editor rules (hook, facts only, safe zone, upload encoding, frame checks), effect ideas (callouts, chart morph, masked type) |
| Vincentwei1021/video-shotcraft | Apache-2.0 | motion vocabulary from its shot cards (blur-slide, slam, punch, shape transitions), deterministic rendering, stills-first review |
| lemomo-ai/lemo-opuscar | code MIT; docs CC BY-NC 4.0 | ideas only (paper collage physics, offline voice + recognition check). No text copied, because its docs are non-commercial |
| 3b1b/manim | MIT | studied for maths/diagram scenes; not bundled. For real equation animation, render a clip with Manim and bring it in with `ingest.py --clip` |
| tt-a1i/archify | Apache-2.0 / MIT | studied for diagram explainers; the `draw` layer covers simple diagrams. For complex ones, export an Archify video and use it as a clip |
| pmndrs/react-three-rapier | MIT | its physics engine, Rapier (`@dimforge/rapier2d-compat`, Apache-2.0), drives the `pile` layer |
| Anthropic slack-gif-creator | Apache-2.0 | GIF palette export idea (`finish.py --gif`) |
| imMamdouhaboammar/motion-graphics-skills | proprietary, all rights reserved | **not used**. Its licence forbids copying or adapting it |

Runtime packages: rembg (MIT) with ISNet and U²-Net models (Apache-2.0), Kokoro voice (Apache-2.0) via kokoro-onnx (MIT), NVIDIA Parakeet speech recognition (CC BY 4.0) via sherpa-onnx (Apache-2.0), Playwright (Apache-2.0), FFmpeg (LGPL/GPL), fonts from Fontsource (OFL-1.1).
