"""python new_project.py <folder> [--mode animation|presenter|mixed] [--theme auto|paper-grid|collage|studio|night]"""
import argparse; from common import *
a = argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('--mode', default='animation', choices=['animation', 'presenter', 'mixed']); a.add_argument('--theme', default='auto'); a = a.parse_args()
P = pathlib.Path(a.dir)
for d in 'input assets/user assets/found assets/cut audio fonts build out'.split(): (P/d).mkdir(parents=True, exist_ok=True)
if not (P/'reel.json').exists():
    save(P/'reel.json', dict(meta=dict(title=P.name, mode=a.mode, theme=a.theme, width=1080, height=1920, fps=30, voice='af_heart', speed=1.05), must_use=[], captions=dict(style='none' if a.mode == 'animation' else 'pop', y=1430, size=84, emph=[]), scenes=[]))
if not (P/'assets/sources.csv').exists(): (P/'assets/sources.csv').write_text('file,origin,url,licence,credit_needed\n')
print('created', P)
