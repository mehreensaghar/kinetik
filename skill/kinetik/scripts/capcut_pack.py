"""python capcut_pack.py <project>  Folder to finish the edit by hand in CapCut (or any editor): one clip per scene, separate voice, effects and captions.
CapCut has no public editing API, so this uses only plain files that it imports. Add --overlay to also draw the graphics alone on a transparent background."""
import shutil; from common import *
P = pathlib.Path(sys.argv[1]); B = load(P/'build/reel.build.json'); O = P/'out/capcut'; shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True); F = B['meta']['fps']
for i, s in enumerate(B['scenes']): run(['ffmpeg', '-v', 'error', '-y', '-i', P/'build/picture.mp4', '-ss', s['start'], '-frames:v', round(s['dur']*F), '-an', '-c:v', 'libx264', '-crf', 15, '-pix_fmt', 'yuv420p', O/f"{i+1:02}_{s['id']}.mp4"])
for f in ('voice_track.wav', 'sfx_track.wav'): shutil.copy(P/'audio'/f, O/f)
shutil.copy(P/'out/captions.srt', O); shutil.copytree(P/'assets/cut', O/'cutouts', dirs_exist_ok=True)
if '--overlay' in sys.argv: subprocess.run([sys.executable, str(SKILL/'scripts/render.py'), str(P), '--alpha'], check=True); shutil.move(P/'out/overlay_alpha.mov', O/'graphics_overlay_transparent.mov')
(O/'READ ME.txt').write_text('1. New project, 9:16. Drag the numbered clips onto the timeline in order.\n2. Drop voice_track.wav and sfx_track.wav at 0:00.\n3. Captions > Import file > captions.srt (only if the video has no captions already).\n4. cutouts/ holds the transparent PNGs. graphics_overlay_transparent.mov, if present, goes on a track above your own footage.\n')
print('pack ready:', O, *sorted(x.name for x in O.iterdir()), sep='\n  ')
