"""Deal a style deck so no two reels (and no two neighbouring scenes) look the same.
  python plan.py <project> --scenes 8 [--seed 123] [--theme auto]
Picks the theme (when meta.theme is "auto") and an accent variant, then per scene: layout, text entrance, picture entrance, hold, transition, camera and picture treatment.
Writes build/style_deck.json and stores the seed in reel.json, so re-runs give the same deck. Run it again with a new --seed for a different deck."""
import argparse, random; from common import *
a = argparse.ArgumentParser(); a.add_argument('project'); a.add_argument('--scenes', type=int); a.add_argument('--seed', type=int); a.add_argument('--theme'); a = a.parse_args()
P = pathlib.Path(a.project); R = load(P/'reel.json'); M = R['meta']
n = a.scenes or len(R.get('scenes') or []) or sys.exit('give --scenes N (how many beats the script has)')
seed = a.seed if a.seed is not None else M.get('seed') if M.get('seed') is not None and not a.scenes else random.randrange(1, 10**6); rnd = random.Random(seed)
theme = a.theme or ('auto' if M.get('themeAuto') and (a.seed is not None or a.scenes) else M.get('theme', 'auto')); mode = M.get('mode', 'animation')
if theme == 'auto': theme = rnd.choice(['paper-grid', 'collage', 'night'] if mode == 'animation' else ['studio', 'paper-grid', 'night'])
ACC = {'paper-grid': [dict(accent='#F29A12', accent2='#4A16A6', accent3='#A8CF45'), dict(accent='#E5484D', accent2='#1F4FD8', accent3='#F2C94C'), dict(accent='#12A36B', accent2='#161616', accent3='#F29A12'), dict(accent='#7A3FF2', accent2='#FF8A3D', accent3='#3CC6E8')],
 'collage': [dict(accent='#D2352B', accent2='#E8B23A', accent3='#3C7A78'), dict(accent='#2F5DA8', accent2='#E8B23A', accent3='#D2352B'), dict(accent='#E86A2C', accent2='#9BB8A2', accent3='#1d1a17')],
 'studio': [dict(accent='#E9511D', mark='#FFB489'), dict(accent='#2952E3', mark='#A9BCFF'), dict(accent='#0E9F6E', mark='#A6E9CF')],
 'night': [dict(accent='#C8FF3E', accent2='#6E5BFF', accent3='#FF6A3D'), dict(accent='#FF3D7F', accent2='#3DD5FF', accent3='#FFC83D'), dict(accent='#3DFFB4', accent2='#FF6A3D', accent3='#6E5BFF')]}
acc = rnd.choice(ACC[theme])
HOOK = ['zoom-detail', 'number-hero', 'diagonal', 'hero-center', 'word-wall', 'full-photo', 'split-compare']
MID = ['hero-center', 'zoom-detail', 'split-compare', 'stack-list', 'number-hero', 'full-photo', 'photo-card', 'callout-object', 'word-wall', 'orbit', 'timeline', 'chart', 'diagonal', 'circle-crop', 'pile']
END = ['word-wall', 'pile', 'orbit', 'hero-center', 'diagonal']
if mode == 'presenter': HOOK, MID, END = ['words-behind', 'disc-orbit', 'full-frame-big-word'], ['full-frame-captions', 'words-behind', 'disc-orbit', 'side-cutouts', 'insert-animation', 'split-frame', 'zoom-punch-word'], ['words-behind', 'full-frame-big-word', 'disc-orbit']
TX = {'paper-grid': ['blur-words', 'mask-up', 'pop', 'blur-letters', 'elastic', 'slam'], 'collage': ['typewriter', 'ransom', 'mask-up', 'pop', 'slam'], 'studio': ['mask-up', 'pop', 'blur-words', 'slam', 'elastic'], 'night': ['slam', 'blur-letters', 'mask-up', 'blur-words', 'elastic']}[theme]
IT = {'collage': ['hinge', 'drop', 'slide-left', 'stamp', 'slide-right', 'rise'], 'night': ['blur', 'flip', 'rise', 'spin', 'pop', 'slide-right']}.get(theme, ['pop', 'drop', 'slide-left', 'rise', 'blur', 'flip', 'slide-right', 'spin'])
TRN = {'collage': ['tear', 'dots', 'cut', 'push', 'flash'], 'night': ['zoom', 'whip', 'flash', 'cut', 'iris', 'blur'], 'studio': ['cut', 'zoom', 'whip', 'cut', 'iris'], 'paper-grid': ['shapes', 'whip', 'zoom', 'push', 'iris', 'cut', 'blur']}[theme]
HOLDS = ['wobble', 'breathe', 'none'] if theme == 'collage' else ['float', 'breathe', 'none', 'float']
CAM = ['push', 'pull', 'drift', 'push', 'none']
FR = ['none', 'none', 'polaroid', 'tape'] if theme == 'collage' else ['none', 'none', 'card', 'polaroid', 'circle']
def deal(pool, k, avoid=2, first=None):
    out = []
    for i in range(k):
        p = first if i == 0 and first else pool; c = [x for x in p if x not in out[-avoid:]] or p; out.append(rnd.choice(c))
    return out
lay = [rnd.choice(HOOK)]
for i in range(1, n):
    p = END if i == n-1 and n > 2 else MID; c = [x for x in p if x not in lay[-3:]] or p; lay.append(rnd.choice(c))
tx, it, ho, cam, fr = deal(TX, n), deal(IT, n), deal(HOLDS, n, 1), deal(CAM, n, 1), deal(FR, n, 1)
tr = ['-']+deal([t for t in TRN], n-1, 1)
slams = 0
for i in range(n):
    if tx[i] == 'slam': slams += 1
    if slams > 2 and tx[i] == 'slam': tx[i] = rnd.choice([t for t in TX if t != 'slam'])
deck = dict(seed=seed, theme=theme, themeOverrides=acc, scenes=[dict(scene=i+1, layout=lay[i], text_in=tx[i], picture_in=it[i], hold=ho[i], transition=tr[i], camera=cam[i], picture_frame=fr[i]) for i in range(n)])
save(P/'build/style_deck.json', deck); M['seed'] = seed
if M.get('theme', 'auto') == 'auto' or a.theme or M.get('themeAuto'): M['themeAuto'] = not a.theme and (M.get('theme', 'auto') == 'auto' or M.get('themeAuto', False)); M['theme'] = theme; M['themeOverrides'] = {**acc, **{k: v for k, v in M.get('themeOverrides', {}).items() if k not in acc}}
save(P/'reel.json', R)
print(f'seed {seed} · theme {theme} · accents {acc}\n'+f"{'#':<3}{'layout':<22}{'text in':<14}{'picture in':<13}{'hold':<9}{'transition':<11}{'camera':<7}frame")
for s in deck['scenes']: print(f"{s['scene']:<3}{s['layout']:<22}{s['text_in']:<14}{s['picture_in']:<13}{s['hold']:<9}{s['transition']:<11}{s['camera']:<7}{s['picture_frame']}")
print('\nLayouts are described in references/layouts.md. Follow the deck; swap a slot only when the content clearly needs another one, and keep neighbours different.')
