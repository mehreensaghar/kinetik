# CapCut

CapCut has no official API or connector for editing a timeline (checked December 2026). Its official developer offering covers plugins inside the editor and AI generation, not automated editing. Community projects (VectCutAPI / CapCutAPI and MCP servers built on it) write CapCut draft files that the desktop app opens. They depend on an undocumented, changing file format and a local server, so this skill does not rely on them.

What this skill gives instead, all plain files CapCut imports:

- `capcut_pack.py <proj>`: one MP4 per scene (so the user can re-order, trim and swap), `voice_track.wav`, `sfx_track.wav`, `captions.srt`, the cutout PNGs, and a READ ME with the four import steps.
- `--overlay`: the graphics alone on a transparent ProRes 4444 layer (`graphics_overlay_transparent.mov`). Put it on a track above their own footage in CapCut, Premiere, DaVinci or Final Cut.

Say this plainly if the user asks for "a CapCut connector". If they want a real CapCut draft anyway, they can run a community draft server on their own computer; offer to map the scenes onto it, and warn that a CapCut update can break it.
