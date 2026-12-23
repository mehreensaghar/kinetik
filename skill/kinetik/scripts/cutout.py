"""Cut the subject out of an image and give it a paper/print treatment.
  python cutout.py in.jpg out.png [--edge none|sticker|torn|scissor] [--treat none|bw|halftone|duotone|poster] [--colors '#1d1a17' '#f3eee1'] [--margin 14] [--no-shadow] [--keep-bg] [--model isnet-general-use|u2net_human_seg] [--box x0,y0,x1,y1]
--box (0-1 fractions) crops first, for picking one object out of a busy picture. --keep-bg keeps the whole photo (torn photo print)."""
import argparse; from common import *
import numpy as np, cv2
from PIL import Image
a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('out'); a.add_argument('--edge', default='none', choices=['none', 'sticker', 'torn', 'scissor']); a.add_argument('--treat', default='none', choices=['none', 'bw', 'halftone', 'duotone', 'poster']); a.add_argument('--colors', nargs=2, default=['#1d1a17', '#f3eee1']); a.add_argument('--margin', type=int, default=14); a.add_argument('--no-shadow', action='store_true'); a.add_argument('--keep-bg', action='store_true'); a.add_argument('--model', default='isnet-general-use'); a.add_argument('--box'); a.add_argument('--size', type=int, default=1100); a.add_argument('--seed', type=int, default=4); a = a.parse_args()
im = Image.open(a.src); had = im.mode in ('RGBA', 'LA', 'P') and np.array(im.convert('RGBA'))[..., 3].min() < 250; im = im.convert('RGBA')
if a.box: x0, y0, x1, y1 = map(float, a.box.split(',')); w, h = im.size; im = im.crop((int(x0*w), int(y0*h), int(x1*w), int(y1*h)))
if max(im.size) < 700: print(f'note: small picture ({im.size[0]}x{im.size[1]}), keep it under about {int(max(im.size)*1.4)}px on screen or find a larger one')
if a.keep_bg: al = np.full(im.size[::-1], 255, 'uint8')
elif had: al = np.array(im)[..., 3]                                # already transparent: keep the maker's edge
else:
    os.environ['U2NET_HOME'] = str(MODELS); from rembg import new_session
    al = np.array(new_session(a.model).predict(im.convert('RGB'))[0])
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 100).astype('uint8'))
    if n > 2: big = st[1:, 4].max(); keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > big*.04]); al = np.where(cv2.dilate(keep.astype('uint8'), np.ones((9, 9))) > 0, al, 0).astype('uint8')
rgb = np.array(im.convert('RGB')); k = a.size/max(rgb.shape[:2]); sz = (round(rgb.shape[1]*k), round(rgb.shape[0]*k)); it = cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4
rgb = cv2.resize(rgb, sz, interpolation=it); al = cv2.resize(al, sz, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
if not had and not a.keep_bg:
    f = al.astype('float32')/255; al = (np.clip((f-.12)/.76, 0, 1)*255).astype('uint8')
    core = (al > 245).astype('uint8'); inner = cv2.erode(core, np.ones((5, 5)))              # repaint the rim from inside, so no background colour halo stays
    if inner.any(): blur = cv2.blur(rgb*inner[..., None].astype('float32'), (25, 25)); wt = cv2.blur(inner.astype('float32'), (25, 25))[..., None]; fill = np.where(wt > .02, blur/np.maximum(wt, .02), rgb); mix = (1-cv2.GaussianBlur(core.astype('float32'), (0, 0), 1.5))[..., None]*.8; rgb = np.clip(rgb*(1-mix)+fill*mix, 0, 255).astype('uint8')
cover = (al > 128).mean(); b = np.concatenate([al[:3].ravel(), al[-3:].ravel(), al[:, :3].ravel(), al[:, -3:].ravel()]); soft = ((al > 25) & (al < 230)).sum()/max(1, (al > 128).sum())
if not a.keep_bg:
    if cover < .04: print('WARNING: almost nothing was kept, try another --model, a --box around the subject, or another picture')
    if (b > 128).mean() > .12: print('WARNING: the subject runs off the picture edge, so it will show a straight cut. Hide that side off-frame or behind paper')
    if soft > .22: print('WARNING: soft, uncertain edge. Look at it before using it')
hexc = lambda h: np.array([int(h.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)], 'float32'); g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
if a.treat != 'none':
    sel = al > 128; lo, hi = np.percentile(g[sel], [2, 98]) if sel.any() else (0, 255); t = np.clip((g-lo)/max(1, hi-lo), 0, 1); D, L = map(hexc, a.colors)
    if a.treat == 'bw': rgb = np.repeat((np.clip((t-.5)*1.2+.5, 0, 1)*255)[..., None], 3, 2).astype('uint8')
    elif a.treat == 'duotone': rgb = (D+(L-D)*t[..., None]).astype('uint8')
    elif a.treat == 'poster': q = np.floor(np.clip(cv2.bilateralFilter(t.astype('float32'), 9, .2, 9), 0, .999)*4)/3; rgb = (D+(L-D)*q[..., None]).astype('uint8')
    else:                                                               # 45 degree dot screen, drawn at 2x so dots stay round
        s = 2; T = cv2.resize(cv2.GaussianBlur(t.astype('float32'), (0, 0), 1.2), None, fx=s, fy=s); yy, xx = np.mgrid[:T.shape[0], :T.shape[1]].astype('float32'); c = np.pi/(3.6*s); u, v = (xx+yy)*.7071*c, (xx-yy)*.7071*c
        scr = (np.cos(u)*np.cos(v)+1)/2; ink = np.clip((scr-np.clip(T*1.08-.02, 0, 1))*5+.5, 0, 1); ink = cv2.resize(ink, sz, interpolation=cv2.INTER_AREA); rgb = (L+(D-L)*ink[..., None]).astype('uint8')
pad = a.margin*2+70; al = np.pad(al, pad); rgb = np.pad(rgb, ((pad, pad), (pad, pad), (0, 0))); H, W = al.shape; f = al.astype('float32')/255; out, oa = rgb.astype('float32'), f
if a.edge != 'none':
    m = (al > 110).astype('uint8'); r = np.random.default_rng(a.seed); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((31, 31)))
    dist = cv2.distanceTransform(1-m, cv2.DIST_L2, 5)
    if a.edge == 'sticker': dist = cv2.GaussianBlur(dist, (0, 0), 6); pa = np.clip(a.margin+4-dist, 0, 1)
    elif a.edge == 'torn':
        nz = lambda s: cv2.resize(r.standard_normal((H//s+2, W//s+2)).astype('float32'), (W, H), interpolation=cv2.INTER_CUBIC)
        pa = np.clip(a.margin*1.1+nz(46)*7+nz(14)*4+nz(4)*1.6-dist, 0, 1)
    else:                                                               # scissors: long straight snips
        cs, _ = cv2.findContours((dist < a.margin).astype('uint8'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); q = np.zeros_like(m)
        cv2.fillPoly(q, [cv2.approxPolyDP(c, 9, True) for c in cs], 255, cv2.LINE_AA); pa = np.maximum(q.astype('float32')/255, f)
    paper = np.full((H, W, 3), 250., 'float32')+cv2.GaussianBlur(r.standard_normal((H, W)).astype('float32'), (0, 0), 1.1)[..., None]*9
    out = paper*(1-f[..., None])+out*f[..., None]; oa = np.maximum(pa, f)
if not a.no_shadow:                                                     # baked once, so rendering stays fast
    sh = np.zeros_like(oa); dy, dx = 20, 9; sh[dy:, dx:] = oa[:-dy, :-dx]; sh = cv2.GaussianBlur(sh, (0, 0), 17)*.36; ed = np.zeros_like(oa); ed[4:, 2:] = oa[:-4, :-2]; sh = np.maximum(sh, cv2.GaussianBlur(ed, (0, 0), 3)*.30)
    na = oa+sh*(1-oa); out = out*(oa/np.maximum(na, 1e-4))[..., None]; oa = na
ys, xs = np.where(oa > .01); res = np.dstack([np.clip(out, 0, 255), oa*255]).astype('uint8')[ys.min():ys.max()+1, xs.min():xs.max()+1]
pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True); Image.fromarray(res).save(a.out); print(f'{a.out}: {res.shape[1]}x{res.shape[0]}, subject fills {cover*100:.0f}% of the picture')
o, i = pathlib.Path(a.out).resolve(), pathlib.Path(a.src).resolve()           # remember which original each cutout came from (licence and must-use checks)
if o.parent.name == 'cut' and o.parent.parent.name == 'assets':
    A = o.parent.parent; j = A/'made_from.json'; m = load(j) if j.exists() else {}
    if A.parent in i.parents: b = i.relative_to(A.parent).as_posix(); m[o.relative_to(A.parent).as_posix()] = m.get(b, b); save(j, m)
