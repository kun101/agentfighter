#!/bin/bash
# heavy.sh <command>: runs a CPU-heavy job in one of three slots, first come first served. Fighter builds (python) queue for slots 1 and 2, everything else for all three, so pictures are never stuck behind builds.
case "$1" in *python*) Q=/tmp/heavyq/build; SL="1 2";; *) Q=/tmp/heavyq/pic; SL="3 2 1";; esac
P=1; case "$* $PWD" in *light/*) P=0;; esac   # work that others wait for goes first
mkdir -p $Q; T=$Q/$P$(date +%s%N).$$; : > "$T"; trap 'rm -f "$T"' EXIT
for t in $(seq 1 3600); do
  first=; for f in "$Q"/*; do if kill -0 "${f##*.}" 2>/dev/null; then first=$f; break; else rm -f "$f"; fi; done
  if [ "$first" = "$T" ]; then for s in $SL; do exec 9>/tmp/heavy.$s.lock; if flock -n 9; then rm -f "$T"; timeout ${HEAVY_MAX:-600} "$@"; exit $?; fi; exec 9>&-; done; fi
  sleep 1
done; echo "no slot"; exit 99
