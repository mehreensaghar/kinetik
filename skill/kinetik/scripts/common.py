"""Shared paths and helpers. Runtime files (models, npm packages) live outside the skill, in ~/.reel-editor (override with REEL_HOME)."""
import os, sys, json, subprocess, re, difflib, pathlib
SKILL = pathlib.Path(__file__).resolve().parent.parent
HOME = pathlib.Path(os.environ.get('REEL_HOME', pathlib.Path.home()/'.reel-editor'))
MODELS, NODE = HOME/'models', HOME/'node_modules'
ASR_DIR = MODELS/'sherpa-onnx-nemo-parakeet_tdt_ctc_110m-en-36000-int8'
def run(cmd, **k):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **k)
    if r.returncode: sys.exit(f"command failed: {' '.join(map(str, cmd[:6]))} ...\n{r.stderr[-1500:]}")
    return r.stdout
def load(p): return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
def save(p, o): p = pathlib.Path(p); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf-8')
def norm(w): return re.sub(r"[^\w]", '', w.lower(), flags=re.UNICODE).replace('_', '')
def probe(p):
    j = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', p]))
    v = next((s for s in j['streams'] if s['codec_type'] == 'video'), None)
    return dict(duration=float(j['format'].get('duration', 0)), video=v, audio=any(s['codec_type'] == 'audio' for s in j['streams']))
def wav16(src):
    import numpy as np
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(src), '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True)
    if r.returncode: sys.exit(r.stderr.decode()[-800:])
    return np.frombuffer(r.stdout, np.int16).astype('float32')/32768
def align(text, asr, t0, t1):
    """Put known words onto recognised word times. The script's spelling wins, the recogniser only supplies the timing."""
    toks = text.split(); A = [norm(w) for w in toks]; B = [norm(w['w']) for w in asr]; out = [None]*len(toks)
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == 'equal' or (op == 'replace' and a1-a0 == b1-b0):
            for k in range(a1-a0): out[a0+k] = [asr[b0+k]['s'], asr[b0+k]['e']]
        elif op == 'replace' and b1 > b0:
            s, e = asr[b0]['s'], asr[b1-1]['e']
            for k in range(a1-a0): out[a0+k] = [s+(e-s)*k/(a1-a0), s+(e-s)*(k+1)/(a1-a0)]
    i = 0
    while i < len(out):                       # words the recogniser missed: share the gap
        if out[i]: i += 1; continue
        j = i
        while j < len(out) and not out[j]: j += 1
        s = out[i-1][1] if i else t0; e = out[j][0] if j < len(out) else t1; e = max(e, s+.05*(j-i))
        for k in range(i, j): out[k] = [s+(e-s)*(k-i)/(j-i), s+(e-s)*(k-i+1)/(j-i)]
        i = j
    return [dict(w=w, s=round(o[0], 3), e=round(max(o[1], o[0]+.05), 3)) for w, o in zip(toks, out)]
