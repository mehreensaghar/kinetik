"""Make the voiceover from each scene's "say" and time every word.
  python voice.py <project>                         offline voice (Kokoro). meta.voice / meta.speed pick the sound
  python voice.py <project> --file recording.wav    your own recording of the whole script
  python voice.py <project> --elevenlabs VOICE_ID   needs ELEVENLABS_API_KEY in the environment
  python voice.py --voices                          list offline voices"""
import argparse, urllib.request; from common import *
import numpy as np, soundfile as sf
a = argparse.ArgumentParser(); a.add_argument('project', nargs='?'); a.add_argument('--file'); a.add_argument('--elevenlabs'); a.add_argument('--voices', action='store_true'); a = a.parse_args()
def kok():
    from kokoro_onnx import Kokoro
    return Kokoro(str(MODELS/'kokoro-v1.0.int8.onnx'), str(MODELS/'voices-v1.0.bin'))
if a.voices: print(' '.join(kok().get_voices())); sys.exit()
from transcribe import words_of
P = pathlib.Path(a.project); R = load(P/'reel.json'); M = R['meta']; V = P/'audio/voice'; V.mkdir(exist_ok=True); lang = M.get('lang', 'en'); SR = 24000; T = {}
S = [s for s in R['scenes'] if s.get('say')]
def put(s, x):
    x = np.asarray(x, 'float32'); on = np.where(np.abs(x) > .012)[0]; x = x[max(0, on[0]-600):on[-1]+1900] if len(on) else x
    sf.write(V/f"{s['id']}.wav", x, SR); d = len(x)/SR
    y = np.interp(np.arange(0, len(x), SR/16000), np.arange(len(x)), x).astype('float32')
    T[s['id']] = dict(dur=round(d, 3), words=align(s['say'], words_of(y, lang=lang), 0, d))
if a.file:
    x = wav16(a.file); asr = words_of(x, lang=lang); W = align(' '.join(s['say'] for s in S), asr, 0, len(x)/16000)
    hi = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', a.file, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype('float32')/32768; k = 0
    for s in S:
        n = len(s['say'].split()); w = W[k:k+n]; nxt = W[k+n]['s'] if k+n < len(W) else len(x)/16000; k += n
        t0, t1 = max(0, w[0]['s']-.06), min(w[-1]['e']+.12, (w[-1]['e']+nxt)/2+.02); sf.write(V/f"{s['id']}.wav", hi[int(t0*SR):int(t1*SR)], SR)
        T[s['id']] = dict(dur=round(t1-t0, 3), words=[dict(w=q['w'], s=round(q['s']-t0, 3), e=round(q['e']-t0, 3)) for q in w])
elif a.elevenlabs:
    key = os.environ.get('ELEVENLABS_API_KEY') or sys.exit('Set ELEVENLABS_API_KEY in the environment first (never paste it into chat).')
    for s in S:
        q = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{a.elevenlabs}?output_format=pcm_24000', json.dumps(dict(text=s.get('say_as', s['say']), model_id=M.get('eleven_model', 'eleven_multilingual_v2'))).encode(), {'xi-api-key': key, 'Content-Type': 'application/json'})
        put(s, np.frombuffer(urllib.request.urlopen(q, timeout=90).read(), np.int16).astype('float32')/32768)
else:
    K = kok(); lc = {'en': 'en-us', 'hi': 'hi', 'es': 'es', 'fr': 'fr-fr', 'it': 'it', 'pt': 'pt-br'}.get(lang) or sys.exit(f'The offline voice does not speak "{lang}". Use --elevenlabs or --file.')
    for s in S: put(s, K.create(s.get('say_as', s['say']), voice=s.get('voice', M.get('voice', 'af_heart')), speed=s.get('speed', M.get('speed', 1.05)), lang=lc)[0])
save(P/'audio/timing.json', T)
for i, t in T.items(): print(f"{i}: {t['dur']:.2f}s  "+' '.join(f"{w['w']}@{w['s']:.2f}" for w in t['words']))
