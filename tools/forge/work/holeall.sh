#!/bin/bash
# the hole search over the other five fighters, one after the other
export NODE_PATH=$(npm root -g); cd /home/user/work3d
for f in gpt gemini grok deepseek muse; do foe=claude
 HEAVY_MAX=1700 ./heavy.sh node holes.js $f $foe pv/hx_$f "sHP,sHK,throw,super,dp,<cHK,<throw,win,ko" 8 > pv/hx_$f.log 2>&1; echo "$f: $(tail -1 pv/hx_$f.log | cut -c1-200)"
done
