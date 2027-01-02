#!/bin/bash
# checkpoint: quick rules tests, syntax, commit and push when good, state of the workflow. usage: chk.sh "commit message"
cd /home/user/agentfighter; T=$(mktemp -d)
(timeout 100 node tests/determinism.js 12 2>&1 | tail -1 > $T/d) & (timeout 100 node tests/moves.js 14 2>&1 | tail -1 > $T/m) & wait; cat $T/d $T/m; bad=0
for f in $(git diff --name-only HEAD | grep '^js/.*\.js$'); do [ -f $f ] && { node --check $f || { echo BAD $f; bad=1; }; }; done
for f in $(git diff --name-only HEAD | grep '\.py$'); do [ -f $f ] && { python3 -m py_compile $f || bad=1; }; done
git status --short | wc -l
if grep -q " 0 differences" $T/d && grep -q "^0 problems" $T/m && [ $bad = 0 ]; then git add -A; git commit -qm "$1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01PyNiie2iMYHFah8VgTEoYa"; git push -q origin claude/tender-knuth-4ddyya; git status -sb | head -1; else echo "NOT COMMITTED"; fi
python3 - <<'P'
import json,glob
p=sorted(glob.glob('/root/.claude/projects/-home-user-agentfighter/*/subagents/workflows/wf_34eaf75b-b95/journal.jsonl'))[-1]; L={}; D={}
for l in open(p):
    j=json.loads(l)
    if j['type']=='started': L[j['agentId']]=j['label']
    elif j['type'] in('result','failed','error'): D[j.get('agentId')]=(j['type'],str(j.get('result') or j.get('error'))[:3500])
print('RUNNING',[v for k,v in L.items() if k not in D]); print('DONE',len(D)); 
import os
f='/home/user/work3d/.seen'; seen=set(open(f).read().split()) if os.path.exists(f) else set()
for k,(t,r) in D.items():
    if k not in seen: print('--',L.get(k),t,r.replace('\n',' '))
open(f,'w').write(' '.join(D))
P
du -cb js/data/stage_*.js | tail -1; ls -la js/three3d.js | awk '{print $5}'; df -h /home | tail -1 | awk '{print $4}'; uptime | sed 's/.*load/load/'; date -u
