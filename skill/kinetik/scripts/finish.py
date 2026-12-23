"""Sound and final file: python finish.py <project> [--music track.mp3] [--music-db -20] [--no-sfx] [--gif]
Voice on top, effects made in code on the animation's own cues, music ducked under the voice, -14 LUFS. Writes out/<title>.mp4, captions.srt and cover.jpg."""
import argparse; from common import *
import numpy as np, soundfile as sf
a = argparse.ArgumentParser(); a.add_argument('project'); a.add_argument('--music'); a.add_argument('--music-db', type=float, default=-20); a.add_argument('--no-sfx', action='store_true'); a.add_argument('--gif', action='store_true'); a = a.parse_args()
P = pathlib.Path(a.project); B = load(P/'build/reel.build.json'); D = B['duration']; SR = 48000; r = np.random.default_rng(2)
def band(n, lo, hi): X = np.fft.rfft(r.standard_normal(n)); f = np.fft.rfftfreq(n, 1/SR); X *= np.exp(-((np.log(np.maximum(f, 1))-np.log((lo*hi)**.5))/np.log(hi/lo)*1.9)**2); y = np.fft.irfft(X, n); return y/np.abs(y).max()
T = lambda d: np.arange(int(d*SR))/SR
def sfx(k):
    if k == 'whoosh': t = T(.5); e = np.sin(np.pi*np.clip(t/.5, 0, 1))**2.2; m = t/.5; return (band(len(t), 250, 1400)*(1-m)+band(len(t), 900, 5200)*m)*e*.34
    if k == 'pop': t = T(.11); return np.sin(2*np.pi*(330*t+420*(1-np.exp(-t*50))/50))*np.exp(-t*42)*.34
    if k == 'tick': t = T(.05); return (np.sin(2*np.pi*2300*t)*.5+band(len(t), 2500, 7000)*.4)*np.exp(-t*110)*.3
    if k == 'type': t = T(.05); return band(len(t), 1500, 6000)*np.exp(-t*95)*.2
    if k == 'soft': t = T(.22); return band(len(t), 500, 2600)*np.sin(np.pi*t/.22)**2*.09
    if k == 'thud': t = T(.4); return (np.sin(2*np.pi*(52*t+60*(1-np.exp(-t*28))/28))*np.exp(-t*11)+band(len(t), 200, 1500)*np.exp(-t*60)*.35)*.55
    if k == 'paper': t = T(.55); g = np.interp(t, np.linspace(0, .55, 28), r.random(28)**1.6); return band(len(t), 1200, 7500)*g*np.sin(np.pi*t/.55)*.42
    if k == 'flash': t = T(.45); return band(len(t), 1500, 9000)*np.exp(-t*9)*.24
    return np.zeros(1)
n = int(D*SR); v = sf.read(P/'audio/mixvoice.wav', dtype='float32')[0]; v = np.pad(v, (0, max(0, n-len(v))))[:n]; has = np.abs(v).max() > .01
if has: act = np.abs(v) > .02; v = v*(.12/np.sqrt((v[act]**2).mean()))
fx = np.zeros(n); last = {}; dens = -1
if not a.no_sfx and (P/'build/events.json').exists():
    for e in load(P/'build/events.json'):
        if e['t']-last.get(e['k'], -9) < .16 or (e['k'] == 'soft' and e['t']-dens < .25): continue
        last[e['k']] = dens = e['t']; x = sfx(e['k']); k = max(0, int(e['t']*SR)); x = x[:max(0, n-k)]; fx[k:k+len(x)] += x
sf.write(P/'audio/voice_track.wav', v, SR); sf.write(P/'audio/sfx_track.wav', fx.astype('float32')*(.62 if has else 1), SR)
inp = ['-i', P/'audio/voice_track.wav', '-i', P/'audio/sfx_track.wav']; g = '[0][1]amix=2:normalize=0[m]'
if a.music: inp += ['-stream_loop', -1, '-i', a.music]; g = f"[0]asplit[v][k];[2]aresample={SR},loudnorm=I=-16,volume={a.music_db+(0 if has else 12)}dB,afade=t=in:d=.4,afade=t=out:st={max(0, D-1.2)}:d=1.2[u];[u][k]sidechaincompress=threshold=.03:ratio=5:attack=20:release=320[d];[v]aformat=channel_layouts=stereo[w];[w][1][d]amix=3:normalize=0:duration=first[m]"
name = re.sub(r'[^\w .-]', '', B['meta'].get('title', 'reel')).strip() or 'reel'; out = P/f'out/{name}.mp4'
quiet = not has and not a.music and np.abs(fx).max() < .01
run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', g+(';[m]anull[o]' if quiet else ';[m]loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[o]'), '-map', '[o]', '-ac', 2, '-t', D, P/'audio/final.wav'])
run(['ffmpeg', '-v', 'error', '-y', '-i', P/'build/picture.mp4', '-i', P/'audio/final.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out])
ts = lambda x: f'{int(x//3600):02}:{int(x//60%60):02}:{int(x%60):02},{int(x%1*1000):03}'; W = B['words']; L, cur = [], []
for w in W:
    cur.append(w)
    if len(cur) >= 7 or re.search(r'[.!?,]$', w['w']): L.append(cur); cur = []
if cur: L.append(cur)
(P/'out/captions.srt').write_text(''.join(f"{i+1}\n{ts(c[0]['s'])} --> {ts(c[-1]['e']+.1)}\n{' '.join(w['w'] for w in c)}\n\n" for i, c in enumerate(L)), encoding='utf-8')
cov = B['meta'].get('cover_at', min(D-.1, B['scenes'][0]['end']-.4)); run(['ffmpeg', '-v', 'error', '-y', '-ss', cov, '-i', out, '-frames:v', 1, '-q:v', 2, P/'out/cover.jpg'])
if a.gif: run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', 'fps=12,scale=360:-1:flags=lanczos,split[x][y];[x]palettegen=max_colors=128[p];[y][p]paletteuse=dither=bayer:bayer_scale=4', P/f'out/{name}.gif'])
j = probe(out); s = j['video']; ok = s['codec_name'] == 'h264' and s['pix_fmt'] == 'yuv420p' and s.get('color_range') == 'tv' and abs(j['duration']-D) < .15 and j['audio']
print(f"{out}: {s['width']}x{s['height']} {s['r_frame_rate']} {j['duration']:.2f}s {out.stat().st_size/1e6:.1f}MB  upload check: {'pass' if ok else 'FAIL'}"); sys.exit(not ok)
