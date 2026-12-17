# usage: P=port PP=profport OUT=dir TAG=x bash r3south.sh
cd /c/Users/Vostro/Documents/lowpower-2026-12-17
. harness/c.sh; . harness/walk.sh
N=/c/Users/Vostro/Documents/node-v26.13.1-win-x64/node.exe
mark boot-$TAG; T0=$(date +%s)
[ -n "$BOOTPROF" ] && curl -s "http://127.0.0.1:$PP/?op=start&us=2000" >/dev/null
go "https://dev.chicago.polecat.live/4d/dev/1904/${Q:-}" >/dev/null
for i in $(seq 1 60); do sleep 10; r=$(ev 'const a=window.__chicago4d; return a?.welcome?.state ?? "none"' 2>/dev/null); case "$r" in *welcome*|*world*) echo "READY $(( $(date +%s)-T0 )) s"; break;; esac; done
[ -n "$BOOTPROF" ] && curl -s "http://127.0.0.1:$PP/?op=stop&name=prof-boot-$TAG"
ev "$(cat harness/linkspy6.js)" >/dev/null
ev "$(cat harness/heldtrack.js)" >/dev/null
ev 'const m=performance.getEntriesByName("boot-prime")[0]; const a=window.__chicago4d; return {bootPrime: m ? {start:Math.round(m.startTime), ms:Math.round(m.duration)} : null, counters:{...a.programWarm.counters}, programs: a.renderer.info.programs?.length, url: location.search}' > $OUT/bootprime-$TAG.json; cat $OUT/bootprime-$TAG.json
mark settle-$TAG; ct "Free roam" >/dev/null; sleep 25
ev 'const s=window.__chicago4d.walker.state; return [s.e,s.n]'
[ -n "$PP" ] && curl -s "http://127.0.0.1:$PP/?op=start&us=1000" >/dev/null
walk s 90 $TAG
[ -n "$PP" ] && curl -s "http://127.0.0.1:$PP/?op=stop&name=prof-$TAG"; echo
ev 'return {slow: window.__linkspy.slow, sum: window.__linkspy.sum, held: window.__held && {frames: window.__held.frames, runs: window.__held.runs.filter(r=>r.frames>1)}, after: window.__chicago4d.programWarm.counters, crash: window.__chicago4d.crashGuard && {l: window.__chicago4d.crashGuard.contextLosses, r: window.__chicago4d.crashGuard.reloads}}' > $OUT/linkspy-$TAG.json
curl -s http://127.0.0.1:$P/state > $OUT/state-$TAG.json
$N -e 'const fs=require("fs");const s=JSON.parse(fs.readFileSync(process.argv[1])); const L=JSON.parse(fs.readFileSync(process.argv[2])).v;
const lt=(re)=>s.long.filter(x=>re.test(x.step)).map(x=>x.ms);
console.log("boot>1s", JSON.stringify(lt(/^boot/).filter(m=>m>1000)), "settle>1s", JSON.stringify(lt(/^settle-/).filter(m=>m>1000)), "walk>1s", JSON.stringify(lt(/^walk-/).filter(m=>m>1000)), "walk long all", JSON.stringify(lt(/^walk-/)));
console.log("slow in-draw", JSON.stringify(L.slow.filter(x=>x.inDraw).map(x=>({ms:x.ms,mat:x.mat,obj:x.obj,gaveUp:x.counters.gaveUp,dd:x.counters.deferredDraws}))), "slow background", L.slow.filter(x=>!x.inDraw).length, "max bg ms", Math.max(0,...L.slow.filter(x=>!x.inDraw).map(x=>x.ms)), "reads", JSON.stringify(L.slow.map(x=>[x.at,x.ms,x.inDraw?"in":"bg",x.readProg&&x.readProg.name])));
console.log("sum", JSON.stringify(L.sum), "held", JSON.stringify(L.held), "counters", JSON.stringify(L.after), "crash", JSON.stringify(L.crash), "errs", s.driverErrors, "pageerr", s.errs.length)' $OUT/state-$TAG.json $OUT/linkspy-$TAG.json
