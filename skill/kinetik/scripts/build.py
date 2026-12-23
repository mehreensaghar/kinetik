"""python build.py <project>  Turn reel.json into build/reel.build.json: real times, resolved word cues, voice track, and a list of problems. Exit 1 if anything must be fixed."""
from common import *
import numpy as np, soundfile as sf
P = pathlib.Path(sys.argv[1]); R = load(P/'reel.json'); M = R['meta']; err, warn = [], []
THEMES = re.findall(r"^ '([\w-]+)':\{", (SKILL/'engine/themes.js').read_text(), re.M); M.setdefault('theme', 'paper-grid')
if M['theme'] == 'auto': sys.exit('FIX: theme is "auto"; run plan.py first, it picks one')
pj = (SKILL/'engine/presets.js').read_text(); keys = lambda n: set(re.findall(r"^ '([\w-]+)':", pj.split(f'export const {n}=')[1].split('\n};')[0].split("'none':()=>0};")[0], re.M)) | {'none'}
TI, II, HO, OU, TR = map(keys, ['TEXT_IN', 'ITEM_IN', 'HOLD', 'OUT', 'TRANS'])
TYPES = {'text', 'counter', 'image', 'clip', 'presenter', 'shape', 'ring', 'circletext', 'draw', 'callout', 'bars', 'pile'}
if M['theme'] not in THEMES: err.append(f"theme {M['theme']} is not one of {THEMES}")
S = R['scenes'] or sys.exit('reel.json has no scenes yet'); src = load(P/'build/source.json') if (P/'build/source.json').exists() else None
sw = load(P/'audio/source.words.json') if src else []; tm = load(P/'audio/timing.json') if (P/'audio/timing.json').exists() else {}
SR = 48000; t = 0.; words, chunks_a = [], []; used = set(); ids = set()
def wav(p, a=None, b=None):
    x, sr = sf.read(p, dtype='float32', always_2d=True); x = x.mean(1)
    if a is not None: x = x[int(a*sr):int(b*sr)]
    return x if sr == SR else np.interp(np.arange(0, len(x), sr/SR), np.arange(len(x)), x).astype('float32')
for i, s in enumerate(S):
    s.setdefault('id', f's{i+1}'); sid = s['id']
    if sid in ids: err.append(f'scene id {sid} is used twice')
    ids.add(sid); s['start'] = round(t, 3); lead = s.get('lead', .12)
    if s.get('src'):
        if not src: err.append(f'{sid}: uses src but no footage was ingested'); continue
        a, b = s['src']; b = min(b, src['duration']); s['src'] = [a, b]; s['dur'] = b-a
        s['words'] = [dict(w=w['w'], s=round(t+w['s']-a, 3), e=round(t+w['e']-a, 3)) for w in sw if a-.02 <= w['s'] < b-.05]
        if s.get('say'): s['words'] = align(s['say'], s['words'], t, t+b-a)      # corrected spelling for captions
        if not s.get('mute'):
            x = wav(P/'audio/source.wav', a, b); n = min(480, len(x)//2); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); chunks_a.append((t, x))
    elif s.get('say'):
        v = tm.get(sid)
        if not v or norm(s['say']) != norm(' '.join(w['w'] for w in v['words'])): err.append(f'{sid}: the voice is missing or older than the script, run voice.py'); continue
        s['dur'] = max(lead+v['dur']+s.get('pad', .22 if i < len(S)-1 else .9), s.get('dur', 0)); chunks_a.append((t+lead, wav(P/f'audio/voice/{sid}.wav')))
        s['words'] = [dict(w=w['w'], s=round(t+lead+w['s'], 3), e=round(t+lead+w['e'], 3)) for w in v['words']]
    elif s.get('dur'): s['words'] = []
    else: err.append(f'{sid}: needs "say", "src" or "dur"'); continue
    s['dur'] = round(round(s['dur']*M['fps'])/M['fps'], 4); s['end'] = round(t+s['dur'], 4); t = s['end']; words += s['words']
def cue(s, v, what):
    """2.1 = seconds into the scene; "@word", "@word#2", "@word+0.2" = when that word is spoken; "end-0.4" = before the scene ends"""
    if v is None: return s['start']+(.05 if s['start'] == 0 else -.15)     # later scenes arrive already moving
    if isinstance(v, (int, float)): return s['start']+v
    if v.startswith('end'): return s['end']+float(v[3:] or 0)
    m = re.match(r'^@(.+?)(?:#(\d+))?([+-][\d.]+)?$', v); hits = [w for w in s['words'] if norm(w['w']) == norm(m[1])] if m else []; n = int(m[2] or 1) if m else 1
    if len(hits) < n: err.append(f"{s['id']}: cue {v} ({what}) is not a word in this scene. Words: {' '.join(w['w'] for w in s['words'])}"); return s['start']
    return max(s['start']-.2 if s['start'] else 0, hits[n-1]['s']-.05+float(m[3] or 0))
cutc = 0; prevtr = []
if not err:
  for i, s in enumerate(S):
    sid = s['id']; tr = s.get('transition', {}); tr = dict(type=tr) if isinstance(tr, str) else tr; s['transition'] = tr; k = tr.get('type', 'cut'); prevtr.append(k)
    if k not in TR: err.append(f'{sid}: transition {k} is not one of {sorted(TR)}')
    if i > 2 and k != 'cut' and prevtr[-3:] == [k]*3: warn.append(f'{sid}: the third {k} transition in a row')
    s['punch'] = [round(cue(s, c, 'punch'), 3) for c in s.get('punch', [])]; beats = [s['start'], *s['punch']]
    if s.get('bgAsset'): used.add(s['bgAsset']); (P/s['bgAsset']).exists() or err.append(f"{sid}: {s['bgAsset']} does not exist")
    for l in s.setdefault('layers', []):
        T = l.get('type'); nm = f"{sid}/{l.get('id', T)}"
        if T not in TYPES: err.append(f'{nm}: type must be one of {sorted(TYPES)}'); continue
        l['t'] = round(cue(s, l.get('at'), nm), 3); beats.append(l['t'])
        if l['t'] >= s['end']: err.append(f'{nm}: appears after the scene has ended')
        if l.get('until') is not None: l['tEnd'] = round(cue(s, l['until'], nm), 3); beats.append(l['tEnd'])
        kin = l.get('in'); ok = TI if T == 'text' else II
        if kin and kin not in ok: err.append(f'{nm}: in "{kin}" is not one of {sorted(ok)}')
        if l.get('hold', 'none') not in HO: err.append(f'{nm}: hold is not one of {sorted(HO)}')
        if l.get('out', 'blur') not in OU: err.append(f'{nm}: out is not one of {sorted(OU)}')
        for A in [l.get('asset'), *[x.get('asset') for x in l.get('items', []) if T == 'pile']]:
            if A: used.add(A); (P/A).exists() or err.append(f'{nm}: {A} does not exist')
        if T == 'image' and not l.get('asset'): err.append(f'{nm}: image needs "asset"')
        if T == 'image' and l.get('frame', 'none') not in ('none', 'polaroid', 'card', 'circle', 'tape'): err.append(f'{nm}: frame must be none, polaroid, card, circle or tape')
        if T == 'clip':
            c = P/'assets/clips'/str(l.get('name'))/'clip.json'; used.add(f"assets/clips/{l.get('name')}")
            if c.exists(): l['clip'] = load(c)
            else: err.append(f"{nm}: run ingest.py --clip {l.get('name')} first")
        if T == 'presenter' and (not src or (l.get('cutout') and 'matte' not in src) or not s.get('src')): err.append(f"{nm}: needs ingested footage{' with --matte' if l.get('cutout') else ''} and a scene \"src\": [from, to]")
        if T == 'presenter' and l.get('cutout') and src and s.get('src') and src.get('matte', {}).get('ranges') and not any(x <= s['src'][0]+.05 and s['src'][1] <= y+.05 for x, y in src['matte']['ranges']): err.append(f"{nm}: the person was only cut out for {src['matte']['ranges']}, run ingest.py again with a wider --matte range")
        if T == 'circletext' and l.get('sync', True):
            q = [w for w in s['words'] if w['s'] >= l['t']-.1]; ws = [norm(x) for x in l['text'].split()]
            for z in range(len(q)-len(ws)+1):
                if [norm(w['w']) for w in q[z:z+len(ws)]] == ws: l['wordTimes'] = [max(s['start'], w['s']-.05) for w in q[z:z+len(ws)]]; beats += l['wordTimes']; break
        if T == 'text':
            n = len(re.sub(r'[*_=|]', ' ', l['text']).split()); hold = l.get('tEnd', s['end'])-l['t']
            if hold < .35+n*.2: warn.append(f"{nm}: {n} words on screen for only {hold:.1f}s")
            if n > 9: warn.append(f'{nm}: {n} words is a lot for one text layer, keep the key phrase')
            if l.get('size', 110) < 44: warn.append(f"{nm}: {l['size']}px text is hard to read on a phone")
    if s.get('words') and (R.get('captions') or {}).get('style', 'none') != 'none' and s.get('captions', True): beats += [w['s'] for w in s['words'][::3]]
    b = sorted(x for x in beats if x < s['end'])+[s['end']]; g = max(y-x for x, y in zip(b, b[1:]))
    if g > 2.6: warn.append(f'{sid}: nothing new happens for {g:.1f}s')
    if i and s['layers'] and min(l.get('t', 9e9) for l in s['layers'])-s['start'] > .08: warn.append(f'{sid}: lands on an empty frame, start one layer at -0.2')
    if i == 0 and len([x for x in beats if x < 1.0]) < 3: warn.append(f'{sid}: the hook is slow, get two things moving in the first second')
# variety: an editor never lets two neighbouring scenes look alike, and gives every beat its own picture
if not err and not M.get('allowRepeat'):
    anim = [s for s in S if not s.get('src')]; pics = lambda s: {l.get('asset') or l.get('name') or l.get('bgAsset') for l in s['layers'] if l['type'] in ('image', 'clip')} | ({s['bgAsset']} if s.get('bgAsset') else set()) | {x.get('asset') for l in s['layers'] if l['type'] == 'pile' for x in l.get('items', []) if x.get('asset')}
    allp = [p for s in anim for p in pics(s)]; distinct = {mf.get(p, p) if (mf := (load(P/'assets/made_from.json') if (P/'assets/made_from.json').exists() else {})) else p for p in allp}
    need = max(2, round(len(anim)*.7)) if M.get('mode', 'animation') == 'animation' else max(1, len(anim)//2)
    if anim and len(distinct) < need: err.append(f'only {len(distinct)} different picture(s) across {len(anim)} animated scenes; give most beats their own picture (aim for {need}+, see references/layouts.md "Picking pictures")')
    for p in set(allp):
        k = sum(p in pics(s) for s in anim)
        if k > 2 and k > len(anim)/3: err.append(f'{p} appears in {k} scenes; show it at most twice and use other pictures for the other beats')
    bare = [s['id'] for s in anim if not pics(s) and not any(l['type'] in ('counter', 'bars', 'draw', 'circletext') for l in s['layers'])]
    if len(bare) > max(1, len(anim)//4): err.append(f'scenes with no picture or graphic: {", ".join(bare)}')
    def sig(s): return tuple(sorted((l['type'], round(l.get('y', 960)/320)) for l in s['layers'] if l['type'] not in ('shape', 'ring')))
    for x, y in zip(S, S[1:]):
        if x.get('layout') and x.get('layout') == y.get('layout'): err.append(f"{x['id']} and {y['id']} use the same layout ({x['layout']}); alternate")
        elif sig(x) == sig(y) and len(sig(x)) > 1: err.append(f"{x['id']} and {y['id']} have the same composition (same kinds of layers in the same places); alternate the layout")
    def hero_in(s):
        t = [l for l in s['layers'] if l['type'] == 'text']; return max(t, key=lambda l: l.get('size', 110)).get('in', 'blur-words') if t else None
    hi = [hero_in(s) for s in S]
    for i in range(2, len(hi)):
        if hi[i] and hi[i] == hi[i-1] == hi[i-2]: err.append(f"{S[i]['id']}: third scene in a row whose main text enters with {hi[i]}")
    tin = [l.get('in', 'blur-words') for s in S for l in s['layers'] if l['type'] == 'text']
    if len(tin) >= 6 and max(map(tin.count, set(tin))) > .5*len(tin): err.append(f"{max(set(tin), key=tin.count)} is used for more than half of the text; mix entrances (see the style deck from plan.py)")
    iin = [l.get('in', 'pop') for s in S for l in s['layers'] if l['type'] in ('image', 'clip')]
    if len(iin) >= 5 and len(set(iin)) < 3: err.append('pictures use fewer than 3 kinds of entrance; mix them')
    trs = [s['transition'].get('type', 'cut') for s in S[1:]]
    if len(trs) >= 4 and len(set(trs)) < 3: warn.append('fewer than 3 kinds of transition')
    if len(S) >= 4 and len({s.get('camera', 'push') for s in S}) == 1: warn.append('every scene uses the same camera move')
    if len(S) >= 4 and not any(s.get('layout') for s in S): warn.append('no scene has a "layout"; run plan.py and follow its deck')
def assetkey(x): return x['file'] if isinstance(x, dict) else x
for q in R.get('must_use', []):                                            # what the user said has to appear
    f = assetkey(q)
    if not (P/f).exists(): err.append(f'must_use: {f} does not exist')
    elif f not in used and not any(load(P/'assets/made_from.json').get(u) == f for u in used if (P/'assets/made_from.json').exists()): err.append(f'must_use: {f} is not in any scene')
import csv
rows = {r['file']: r for r in csv.DictReader(open(P/'assets/sources.csv', encoding='utf-8'))} if (P/'assets/sources.csv').exists() else {}
mf = load(P/'assets/made_from.json') if (P/'assets/made_from.json').exists() else {}
for u in sorted(used):
    r = rows.get(u) or rows.get(mf.get(u, ''))
    if not r: warn.append(f'{u}: no line in assets/sources.csv, so its licence is unknown')
    elif not (r.get('licence') or '').strip() or 'unknown' in r['licence'].lower(): warn.append(f'{u}: licence is unknown')
cap = {**dict(style='none', y=1430, size=84, emph=[], max=3), **(R.get('captions') or {})}; em = {norm(x) for x in cap['emph']}; ch = []
if cap['style'] != 'none' and not err:
    if cap['style'] not in ('pop', 'karaoke', 'box'): err.append('captions.style must be none, pop, karaoke or box')
    for s in S:
        if s.get('captions', True) is False: continue
        cur = []
        def flush():
            if cur: ch.append(dict(s=round(cur[0]['s']-.05, 3), words=[dict(w=w['w'], s=round(w['s']-.05, 3), t=w['e'], e=norm(w['w']) in em) for w in cur], last=cur[-1]['e'], end=s['end'], foot=any(l['type'] == 'presenter' and not l.get('cutout') for l in s['layers']), **({'y': s['captionY']} if 'captionY' in s else {}))); cur.clear()
        for w in s['words']:
            if cur and (len(cur) >= cap['max'] or len(' '.join(x['w'] for x in cur))+len(w['w']) > 20 or w['s']-cur[-1]['e'] > .5): flush()
            cur.append(w)
            if re.search(r'[.,!?;:]$', w['w']): flush()
        flush()
    for x, y in zip(ch, ch[1:]+[None]): x['e'] = round(min(x['last']+.45, x['end'], y['s'] if y else 1e9), 3)
faces = []
for f, ws in {'inter-tight': [500, 600, 700, 800, 900], 'playfair-display': [700, 800, 900], 'instrument-serif': [400], 'anton': [400], 'archivo-black': [400], 'im-fell-english': [400], 'space-mono': [400, 700], 'caveat-brush': [400]}.items():
    n = ' '.join(x.capitalize() for x in f.split('-')).replace('Im Fell', 'IM Fell')
    for w in ws:
        for st in ('normal', 'italic'):
            q = NODE/f'@fontsource/{f}/files/{f}-latin-{w}-{st}.woff2'
            if q.exists(): faces.append(f"@font-face{{font-family:'{n}';font-weight:{w};font-style:{st};src:url(/n/@fontsource/{f}/files/{q.name})}}")
for q in (P/'fonts').glob('*.*'):                                          # any font dropped in fonts/ is usable by its file name
    if q.suffix.lower() in ('.ttf', '.otf', '.woff', '.woff2'): faces.append(f"@font-face{{font-family:'{q.stem}';font-weight:100 900;src:url('/p/fonts/{q.name}')}}")
if not err:
    n = int((t+.05)*SR); mix = np.zeros(n, 'float32')
    for at, x in chunks_a: k = int(at*SR); x = x[:n-k]; mix[k:k+len(x)] += x
    sf.write(P/'audio/mixvoice.wav', mix, SR)
    save(P/'build/reel.build.json', dict(meta=M, duration=round(t, 3), scenes=S, captions=dict(cap, chunks=ch), source=src, fontFaces=''.join(faces), words=words))
    print(f'{len(S)} scenes, {t:.1f}s'); [print(f"  {s['id']:<10}{s['start']:6.2f}-{s['end']:<6.2f} {s['transition'].get('type', 'cut'):<7}"+', '.join(f"{l.get('id', l['type'])}@{l['t']-s['start']:.2f}" for l in s['layers'])) for s in S]
for w in warn: print('check:', w)
for e in err: print('FIX:', e)
sys.exit(bool(err))
