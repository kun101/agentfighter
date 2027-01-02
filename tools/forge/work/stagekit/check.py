# check.py <stage>: measures the last view.sh pictures against the targets of the two stage specs, and the file against its budget
import sys, os, json, numpy as np
from PIL import Image
k = sys.argv[1]; L = lambda a: a @ np.array([.2126, .7152, .0722])
for q in ('empty', 'left', 'right', 'mid'):
    f = f'stagekit/{k}/v/{k}_{q}.png'
    if not os.path.exists(f): continue
    a = np.asarray(Image.open(f).convert('RGB')).astype(float); h = len(a); b, g = a[int(h * .35):int(h * .69)].reshape(-1, 3), a[int(h * .75):int(h * .99)]; sat = lambda x: ((x.max(1) - x.min(1)) / np.maximum(x.max(1), 1)).mean(); l = L(b); gl = L(g); print(f'{q:6} band: median {np.median(l):.0f} (want 46-102, core and trench may be 40) spread {l.std():.0f} (max 45) sat {sat(b):.2f} (max .45) clipped {(b.max(1) > 248).mean() * 100:.1f}% (max 1.5)   floor: median {np.median(gl):.0f} (38-82) p95 {np.percentile(gl, 95):.0f} (max 140) sharp {np.abs(np.diff(gl, axis=1)).mean():.1f} (min 3)')
f = f'stagekit/{k}/stage_{k}.json'
if os.path.exists(f): d = json.load(open(f)); print('file', os.path.getsize(f) // 1024, 'KB |', ' '.join(f"{l['name']} {(len(l['img']) + len(l.get('emi', ''))) // 1024}" for l in d['layers']), '|', ' '.join(f'{n} {len(json.dumps(d[n])) // 1024}' for n in ('floor', 'crowd', 'wall') if n in d))
