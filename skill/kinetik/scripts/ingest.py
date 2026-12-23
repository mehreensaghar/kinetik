"""Bring footage in.
  python ingest.py <project> video1.mp4 [video2.mp4 ...] [--matte [0-2.5,6-9]] [--lang en] [--focus 0.5]   source footage (joined in order, cropped to 9:16).
     --matte cuts the person out of every frame (about 15s of work per second of footage); give ranges to do only the parts you need
  python ingest.py <project> --clip name file.gif|file.mp4|file.webm                            a GIF or clip to use as a layer (alpha is kept)"""
import argparse, shutil, tempfile; from common import *
a = argparse.ArgumentParser(); a.add_argument('project'); a.add_argument('files', nargs='*'); a.add_argument('--clip'); a.add_argument('--matte', nargs='?', const='all'); a.add_argument('--lang', default='en'); a.add_argument('--focus', type=float, default=.5); a.add_argument('--model', default='u2net_human_seg'); a.add_argument('--matte-step', type=int, default=2); a = a.parse_args()
P = pathlib.Path(a.project); M = load(P/'reel.json')['meta']; W, H, F = M['width'], M['height'], M['fps']
if a.clip:
    d = P/'assets/clips'/a.clip; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    f = a.files[0]; dec = ['-c:v', 'libvpx-vp9'] if f.endswith('.webm') else []
    run(['ffmpeg', '-v', 'error', *dec, '-i', f, '-an', '-vf', f"fps={F},scale='min(1080,iw)':-2:flags=lanczos,format=rgba", '-start_number', 1, d/'%05d.png'])
    n = len(list(d.glob('*.png'))); save(d/'clip.json', dict(dir=f'assets/clips/{a.clip}', fps=F, count=n, ext='png')); print(f'clip "{a.clip}": {n} frames, {n/F:.1f}s'); sys.exit()
parts = []
with tempfile.TemporaryDirectory() as T:
    for i, f in enumerate(a.files):
        p = probe(f)
        if not p['video']: sys.exit(f'{f} has no picture')
        o = f'{T}/{i}.mp4'; au = [] if p['audio'] else ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
        if p['video']['height'] < 1080: print(f"note: {f} is only {p['video']['width']}x{p['video']['height']}, it will look soft at full screen")
        run(['ffmpeg', '-v', 'error', '-y', '-i', f, *au, '-map', '0:v:0', '-map', '0:a:0' if p['audio'] else '1:a', '-shortest', '-vf', f"fps={F},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-ow)*{a.focus}:(ih-oh)/2,setsar=1", '-c:v', 'libx264', '-crf', 14, '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-ar', 48000, '-ac', 2, '-f', 'mov', o]); parts.append(o)
    pathlib.Path(f'{T}/l.txt').write_text(''.join(f"file '{p}'\n" for p in parts))
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', 0, '-i', f'{T}/l.txt', '-c', 'copy', P/'build/source.mov'])
fr = P/'build/frames'; shutil.rmtree(fr, ignore_errors=True); fr.mkdir()
run(['ffmpeg', '-v', 'error', '-i', P/'build/source.mov', '-q:v', 2, '-start_number', 1, fr/'%05d.jpg'])
run(['ffmpeg', '-v', 'error', '-y', '-i', P/'build/source.mov', '-vn', P/'audio/source.wav'])
n = len(list(fr.glob('*.jpg'))); src = dict(duration=round(n/F, 3), frames=dict(dir='build/frames', fps=F, count=n, ext='jpg'))
from transcribe import words_of
words = words_of(wav16(P/'audio/source.wav'), lang=a.lang); save(P/'audio/source.words.json', words)
if a.matte:
    os.environ['U2NET_HOME'] = str(MODELS); import cv2, numpy as np; from PIL import Image; from rembg import new_session
    s = new_session(a.model); mt = P/'build/matte'; shutil.rmtree(mt, ignore_errors=True); mt.mkdir(); prev = None; rg = [[0, n/F]] if a.matte == 'all' else [[float(y) for y in x.split('-')] for x in a.matte.split(',')]; done = 0
    for k in range(1, n+1):
        if not any(x-.6 <= (k-1)/F <= y+.6 for x, y in rg): prev = None; continue
        done += 1
        im = cv2.imread(str(fr/f'{k:05d}.jpg'))
        if prev is None or (k-1) % a.matte_step == 0:
          small = Image.fromarray(cv2.cvtColor(cv2.resize(im, (W//3, H//3), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))
          raw = np.array(s.predict(small)[0]).astype('float32')
        m = raw
        if prev is not None:                   # calm edge flicker, but let real movement through
            d = cv2.GaussianBlur(cv2.absdiff(m, prev), (0, 0), 4); w = np.clip(d/60, .45, 1); m = prev*(1-w)+m*w
        prev = m; q = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC); q = np.clip((cv2.GaussianBlur(q, (0, 0), 1.6)-70)*1.65, 0, 255).astype('uint8')
        Image.fromarray(np.dstack([im[..., ::-1], q])).save(mt/f'{k:05d}.webp', quality=86, method=0)
        if done % 60 == 0: print(f'person cutout: {done} frames', flush=True)
    src['matte'] = dict(dir='build/matte', fps=F, count=n, ext='webp', ranges=rg)
save(P/'build/source.json', src)
gaps = [(x['e'], y['s']) for x, y in zip(words, words[1:]) if y['s']-x['e'] > .55]
run(['ffmpeg', '-v', 'error', '-y', '-i', P/'build/source.mov', '-frames:v', 1, '-vf', f'fps=12/{max(1, n/F):.3f},scale=270:-1,tile=6x2', P/'build/source_sheet.jpg'])
print(f"source {n/F:.1f}s, {len(words)} words\ntranscript: {' '.join(w['w'] for w in words)}\npauses worth cutting: {', '.join(f'{x:.2f}-{y:.2f}' for x, y in gaps) or 'none'}\nlook at build/source_sheet.jpg")
