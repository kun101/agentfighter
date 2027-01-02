#!/bin/bash
# ship.sh <stage>: puts the last run into the game. Do this only with a full run (40 spp or more, width 2400).
cd /home/user/agentfighter; (printf '(window.A3D=window.A3D||{}).stage_%s=' $1; cat /home/user/work3d/stagekit/$1/stage_$1.json; echo ';') > js/data/stage_$1.js.tmp && mv js/data/stage_$1.js.tmp js/data/stage_$1.js; ls -la js/data/stage_$1.js | awk '{print int($5/1024), "KB"}'
