#!/bin/bash
# draft.sh <stage> [spp=10] [width=1200] [only=near,crowd]: renders a stage into work3d/stagekit/<stage>/ . The game's own file is not touched.
cd /home/user/work3d; O=stagekit/$1; mkdir -p $O; A=""; [ -n "$4" ] && A="$4"; HEAVY_MAX=${HEAVY_MAX:-3000} ./heavy.sh v/bin/python /home/user/agentfighter/tools/forge/stages.py $1 $O ${2:-10} ${3:-1200} $A > $O/log.txt 2>&1
grep -n "Traceback" -A30 $O/log.txt | tail -6 | cut -c1-240; grep "^layer\|^  mask\|^built\|^done\|^file\|^tile\|^floor\|^crowd\|^end wall\|^wall\|^deco\|^!!" $O/log.txt
