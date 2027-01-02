cd /tmp/claude-0/s/336307098625/scratchpad
for l in 1 2 3; do node prof.js ${1:-7} $l '' '' $((l*1000)) q & done; node prof.js ${1:-7} 2.5 '' '' 7000 q & wait
