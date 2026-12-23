"""python transcribe.py <media> <out.json> [--lang en]  -> [{w,s,e}]. English runs offline; other languages use faster-whisper if it is installed."""
from common import *
import numpy as np
_r = None
def words_of(x, sr=16000, lang='en'):
    global _r
    if lang != 'en':
        try: from faster_whisper import WhisperModel
        except ImportError: sys.exit('Non-English needs: pip install faster-whisper (its model downloads from huggingface.co).')
        segs, _ = WhisperModel('small', compute_type='int8').transcribe(x, language=lang, word_timestamps=True)
        return [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for s in segs for w in s.words]
    import sherpa_onnx
    _r = _r or sherpa_onnx.OfflineRecognizer.from_nemo_ctc(model=str(ASR_DIR/'model.int8.onnx'), tokens=str(ASR_DIR/'tokens.txt'))
    out, i, n = [], 0, len(x)
    while i < n:
        j = min(n, i+24*sr)
        if j < n:                              # cut long audio at the quietest moment, never mid-word
            z = x[j-6*sr:j]; e = [np.abs(z[k:k+1600]).mean() for k in range(0, len(z)-1600, 800)]; j = j-6*sr+int(np.argmin(e))*800+800
        seg = np.concatenate([x[i:j], np.zeros(sr//2, 'float32')]); s = _r.create_stream(); s.accept_waveform(sr, seg); _r.decode_stream(s)
        cur = None
        for t, ts in zip(s.result.tokens, s.result.timestamps):
            T = i/sr+ts
            if t.startswith((' ', '▁')) or cur is None:
                if cur: out.append(cur)
                cur = dict(w=t.strip(' ▁'), s=T, e=T+.12)
            else:
                cur['w'] += t
                if re.search(r'\w', t): cur['e'] = T+.12        # punctuation arrives late, it must not stretch the word
        if cur: out.append(cur)
        i = j
    out = [w for w in out if w['w']]
    for a, b in zip(out, out[1:]+[None]):
        a['e'] = round(min(a['e']+.12, b['s']) if b else a['e']+.15, 3); a['s'] = round(max(0, a['s']-.04), 3)
    return out
if __name__ == '__main__':
    lang = sys.argv[sys.argv.index('--lang')+1] if '--lang' in sys.argv else 'en'
    w = words_of(wav16(sys.argv[1]), lang=lang); save(sys.argv[2], w); print(len(w), 'words:', ' '.join(x['w'] for x in w))
