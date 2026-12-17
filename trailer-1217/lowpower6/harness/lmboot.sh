# usage: P=7801 PP=7901 OUT=dir TAG=x bash lmboot.sh : profiled fresh 1904 boot to ready, long tasks
cd /c/Users/Vostro/Documents/lowpower-2026-12-17
. harness/c.sh
go about:blank >/dev/null; sleep 3
mark boot-$TAG; T0=$(date +%s)
curl -s "http://127.0.0.1:$PP/?op=start&us=2000" >/dev/null
go "https://dev.chicago.polecat.live/4d/dev/1904/" >/dev/null
for i in $(seq 1 70); do sleep 10; r=$(ev 'const a=window.__chicago4d; return a?.welcome?.state ?? "none"' 2>/dev/null); case "$r" in *welcome*|*world*) echo "READY $(( $(date +%s)-T0 )) s"; break;; esac; done
curl -s "http://127.0.0.1:$PP/?op=stop&name=prof-boot-$TAG"; echo
ev 'return [innerWidth, innerHeight, performance.getEntriesByName("boot-prime")[0]?.duration]'
curl -s http://127.0.0.1:$P/state > $OUT/state-$TAG.json
/c/Users/Vostro/Documents/node-v26.13.1-win-x64/node.exe -e 'const s=JSON.parse(require("fs").readFileSync(process.argv[1])); console.log("boot>1s", JSON.stringify(s.long.filter(x=>x.ms>1000).map(x=>x.at+":"+x.ms)), "hits", JSON.stringify(s.hits))' $OUT/state-$TAG.json
