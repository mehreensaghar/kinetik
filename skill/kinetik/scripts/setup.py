"""One-time setup: python setup.py [--check]. Installs into ~/.reel-editor; safe to run again."""
import sys, shutil, subprocess, urllib.request, tarfile, importlib.util
from common import *
G = 'https://github.com/'
FILES = {'isnet-general-use.onnx': G+'danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx',
 'u2net_human_seg.onnx': G+'danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx',
 'kokoro-v1.0.int8.onnx': G+'thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx',
 'voices-v1.0.bin': G+'thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin',
 'asr.tar.bz2': G+'k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet_tdt_ctc_110m-en-36000-int8.tar.bz2'}
NPM = ['gsap@3', '@dimforge/rapier2d-compat@0.21']+['@fontsource/'+f for f in 'inter-tight playfair-display instrument-serif anton archivo-black im-fell-english space-mono caveat-brush'.split()]
PIP = {'rembg': 'rembg', 'onnxruntime': 'onnxruntime', 'kokoro_onnx': 'kokoro-onnx', 'sherpa_onnx': 'sherpa-onnx', 'soundfile': 'soundfile', 'cv2': 'opencv-python-headless', 'PIL': 'pillow', 'numpy': 'numpy', 'playwright': 'playwright'}
def state():
    m = [f'{t} (install it with your system package manager)' for t in ('ffmpeg', 'ffprobe', 'npm') if not shutil.which(t)]
    m += [f'python package {p}' for k, p in PIP.items() if not importlib.util.find_spec(k)]
    m += [f'model {f}' for f in FILES if not ((MODELS/f).exists() if f != 'asr.tar.bz2' else (ASR_DIR/'tokens.txt').exists())]
    m += [f'npm {n}' for n in NPM if not (NODE/n.rsplit('@', 1)[0] if n.rfind('@') > 0 else NODE/n).exists()]
    return m
if '--check' in sys.argv:
    m = state(); print('ready' if not m else 'missing:\n  '+'\n  '.join(m)); sys.exit(bool(m))
MODELS.mkdir(parents=True, exist_ok=True)
need = [p for k, p in PIP.items() if not importlib.util.find_spec(k)]
if need:
    c = [sys.executable, '-m', 'pip', 'install', '-q', *need]
    if subprocess.run(c).returncode: subprocess.run(c+['--break-system-packages'], check=True)
npm = shutil.which('npm')
if npm and any(x.startswith('npm ') for x in state()):
    (HOME/'package.json').exists() or (HOME/'package.json').write_text('{"private":true}')
    subprocess.run([npm, 'install', '--no-audit', '--no-fund', '--ignore-scripts', '--silent', *NPM], cwd=HOME, check=True)
for f, u in FILES.items():
    if f == 'asr.tar.bz2' and (ASR_DIR/'tokens.txt').exists() or (MODELS/f).exists(): continue
    print('downloading', f, flush=True); tmp = MODELS/(f+'.part'); urllib.request.urlretrieve(u, tmp); tmp.replace(MODELS/f)
    if f.endswith('.bz2'):
        with tarfile.open(MODELS/f) as t: t.extractall(MODELS, filter='data')
        (MODELS/f).unlink()
def browser():
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            for kw in ({'channel': 'chrome'}, {}, {'channel': 'msedge'}):
                try: p.chromium.launch(**kw).close(); return True
                except Exception: pass
    except Exception: pass
    return False
if not browser(): print('installing a browser to draw with', flush=True); subprocess.run([sys.executable, '-m', 'playwright', 'install', 'chromium'])
m = state() + ([] if browser() else ['a browser (python -m playwright install chromium)']); print('ready' if not m else 'still missing:\n  '+'\n  '.join(m)); sys.exit(bool(m))
