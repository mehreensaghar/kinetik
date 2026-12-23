"""Draw the reel.
  python render.py <project> --stills 0.5,2,3.4     contact sheet of those moments + layout check (do this first)
  python render.py <project> --auto                 same, at the settled and busiest moment of every scene
  python render.py <project>                        full picture, build/picture.mp4
  python render.py <project> --alpha                overlay only, transparent ProRes for CapCut/Premiere (backgrounds off)
Options: --from/--to seconds (draw a part), --workers 2, --scale 1"""
import argparse, threading, http.server, functools, mimetypes, multiprocessing as mp, math; from common import *
a = argparse.ArgumentParser(); a.add_argument('project'); a.add_argument('--stills'); a.add_argument('--auto', action='store_true'); a.add_argument('--alpha', action='store_true'); a.add_argument('--from', dest='t0', type=float, default=0); a.add_argument('--to', dest='t1', type=float); a.add_argument('--workers', type=int, default=max(1, min(4, os.cpu_count() or 2))); a.add_argument('--port', type=int, default=0)
mimetypes.add_type('text/javascript', '.mjs'); mimetypes.add_type('text/javascript', '.js'); mimetypes.add_type('image/webp', '.webp')
def serve(P, alpha):
    roots = {'e': SKILL/'engine', 'n': NODE, 'p': P.resolve()}
    class Q(http.server.SimpleHTTPRequestHandler):
        def translate_path(self, path):
            parts = [x for x in urllib.parse.unquote(path.split('?')[0]).split('/') if x and x != '..']
            return str(roots.get(parts[0], SKILL/'none').joinpath(*parts[1:])) if parts else ''
        def do_GET(self):
            if alpha and self.path.endswith('reel.build.json'):
                b = load(P/'build/reel.build.json'); b['meta']['background'] = 'transparent'
                for s in b['scenes']: s['background'] = 'none'; s['transition'] = {'type': 'cut'}; s['layers'] = [l for l in s['layers'] if l['type'] != 'presenter']
                d = json.dumps(b).encode(); self.send_response(200); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(d))); self.end_headers(); self.wfile.write(d); return
            super().do_GET()
        def log_message(self, *x): pass
    h = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Q); threading.Thread(target=h.serve_forever, daemon=True).start(); return h.server_port
import urllib.parse
def page(pw, port, M):
    args = ['--force-color-profile=srgb', '--hide-scrollbars', '--allow-file-access-from-files']; b = None
    for kw in ({'channel': 'chrome'}, {}, {'channel': 'msedge'}):
        try: b = pw.chromium.launch(args=args, **kw); break
        except Exception as x: last = x
    if not b: sys.exit(f'No browser to draw with. Run: python -m playwright install chromium\n{str(last)[:300]}')
    pg = b.new_page(viewport=dict(width=M['width'], height=M['height'])); logs = []; pg.on('pageerror', lambda x: logs.append(str(x))); pg.on('console', lambda m: logs.append(m.text) if m.type == 'error' else None)
    pg.goto(f'http://127.0.0.1:{port}/e/index.html')
    try: pg.wait_for_function('window.ready===true', timeout=60000)
    except Exception: sys.exit('the reel did not load:\n'+'\n'.join(logs[-6:]))
    return b, pg, logs
def work(P, port, M, k0, k1, out, alpha):
    from playwright.sync_api import sync_playwright
    q = ['-f', 'image2pipe', '-framerate', M['fps'], '-c:v', 'png' if alpha else 'mjpeg', '-i', '-']; enc = ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le'] if alpha else ['-vf', 'scale=in_range=pc:in_color_matrix=bt601:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-profile:v', 'high', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', M['fps']]
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', *map(str, q), *map(str, enc), str(out)], stdin=subprocess.PIPE)
    with sync_playwright() as pw:
        b, pg, _ = page(pw, port, M)
        for k in range(k0, k1):
            pg.evaluate('t=>seek(t)', k/M['fps']); ff.stdin.write(pg.screenshot(type='png', omit_background=True) if alpha else pg.screenshot(type='jpeg', quality=95))
            if (k-k0) % 90 == 0: print(f'  frame {k}', flush=True)
        b.close()
    ff.stdin.close(); sys.exit(ff.wait())
if __name__ == '__main__':
    a = a.parse_args(); P = pathlib.Path(a.project); B = load(P/'build/reel.build.json'); M = B['meta']; port = serve(P, a.alpha)
    if a.stills or a.auto:
        from playwright.sync_api import sync_playwright; from PIL import Image, ImageDraw
        T = [float(x) for x in a.stills.split(',')] if a.stills else sorted({round(x, 2) for s in B['scenes'] for x in (s['start']+.45*s['dur'], max(s['start'], s['end']-.35))}); bad = {}; ims = []; d = P/'build/stills'; d.mkdir(exist_ok=True); [f.unlink() for f in d.glob('*.jpg')]
        with sync_playwright() as pw:
            b, pg, logs = page(pw, port, M)
            for t in T:
                pg.evaluate('t=>seek(t)', t); f = d/f'{t:06.2f}.jpg'; pg.screenshot(path=str(f), type='jpeg', quality=90); ims.append((t, Image.open(f).convert('RGB').resize((324, round(324*M['height']/M['width'])))))
                for x in pg.evaluate('t=>audit(t)', t): bad.setdefault(x, []).append(t)
            b.close()
        c = min(6, len(ims)); h = ims[0][1].height+26; sh = Image.new('RGB', (c*334, math.ceil(len(ims)/c)*h), '#777'); dr = ImageDraw.Draw(sh)
        for i, (t, im) in enumerate(ims): x, y = (i % c)*334+5, (i//c)*h; sh.paste(im, (x, y+22)); dr.text((x+4, y+5), f'{t:.2f}s', fill='white')
        sh.save(P/'build/sheet.jpg', quality=88); print('look at', P/'build/sheet.jpg'); [print(f"FIX layout at {', '.join(f'{t:.2f}' for t in v)}s: {k}") for k, v in bad.items()] or print('layout check: clean'); [print('page error:', x) for x in logs[:5]]; sys.exit()
    k0, k1 = round(a.t0*M['fps']), round((a.t1 or B['duration'])*M['fps']); n = max(1, min(a.workers, (k1-k0)//30 or 1)); cut = [k0+(k1-k0)*i//n for i in range(n+1)]; ext = 'mov' if a.alpha else 'mp4'; outs = [P/f'build/part{i}.{ext}' for i in range(n)]
    ps = [mp.get_context('spawn').Process(target=work, args=(P, port, M, cut[i], cut[i+1], outs[i], a.alpha)) for i in range(n)]; [p.start() for p in ps]; [p.join() for p in ps]
    if any(p.exitcode for p in ps): sys.exit('drawing failed, see the message above')
    (P/'build/parts.txt').write_text(''.join(f"file '{o.name}'\n" for o in outs)); out = P/('out/overlay_alpha.mov' if a.alpha else 'build/picture.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', P/'build/parts.txt', '-c', 'copy', '-movflags', '+faststart', out]); [o.unlink() for o in outs]
    from playwright.sync_api import sync_playwright
    if not a.alpha:
        with sync_playwright() as pw: b, pg, _ = page(pw, port, M); save(P/'build/events.json', pg.evaluate('reel.events')); b.close()
    print('drew', out, f'{(k1-k0)/M["fps"]:.1f}s')
