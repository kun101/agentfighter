#!/bin/bash
# view.sh <stage> [shots=empty,left,right,zoom,wall,ko] [more view.js options]: pictures of the draft in real fights -> stagekit/<stage>/v.jpg . SHIPPED=1 shows the game's own file.
cd /home/user/work3d; export NODE_PATH=$(npm root -g); K=$1; S=${2:-shots=empty,left,right,zoom,wall,ko}; shift 2; J="json=stagekit/$K/stage_$K.json"; [ -n "$SHIPPED" ] && J=""
HEAVY_MAX=900 ./heavy.sh node stagekit/view.js $K stagekit/$K/v $J $S "$@" 2>&1 | cut -c1-900
v/bin/python - $K "${S#shots=}" <<'P'
import sys, os
from PIL import Image
k, s = sys.argv[1:3]; f = [f'stagekit/{k}/v/{k}_{q}.png' for q in s.split(',')]; a = [Image.open(x).convert('RGB') for x in f if os.path.exists(x)]; c = min(2, len(a)); w, h = 960, 540; o = Image.new('RGB', (c * w, -(-len(a) // c) * h))
for i, m in enumerate(a): o.paste(m.resize((w, h)), (i % c * w, i // c * h))
o.save(f'stagekit/{k}/v.jpg', quality=90)
P
v/bin/python stagekit/check.py $K
