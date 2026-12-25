#!/bin/zsh
# gated.sh <script.mjs> <year> <outdir>: wait for 30 s with no other shoot/film, run, log any overlap.
others() { ps -axo pid,etime,command | grep -Ei 'shoot_|ffmpeg|site_films|walk\.mjs|film\.py|node tools/' | grep -v grep | grep -v t4292 | cut -c1-150; }
quiet=0; while [ $quiet -lt 6 ]; do if [ -n "$(others)" ]; then quiet=0; else quiet=$((quiet+1)); fi; sleep 5; done
mkdir -p $3; echo "start $(date +%T) load $(uptime | sed 's/.*averages: //')" > $3/overlap-$2.log
node $1 $2 $3 > $3/run-$2.log 2>&1 & pid=$!
while kill -0 $pid 2>/dev/null; do o="$(others)"; [ -n "$o" ] && echo "$(date +%T) $o" >> $3/overlap-$2.log; sleep 3; done
wait $pid; echo "end $(date +%T) exit $? load $(uptime | sed 's/.*averages: //')" >> $3/overlap-$2.log; cat $3/overlap-$2.log
