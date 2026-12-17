# usage: P=port TAG=x NSTART=-3430 N=12 bash burst.sh  (run alongside a south walk)
# Waits until the walker passes north NSTART, then takes N screenshots ~0.25 s apart and logs each shot's time and the
# walker's position / programWarm counters, to see whether the coachman or brougham pops in late.
cd /c/Users/Vostro/Documents/lowpower-2026-12-17
. harness/c.sh
NSTART=${NSTART:--3430}; N=${N:-12}
for i in $(seq 1 400); do
  n=$(ev 'const s=window.__chicago4d?.walker?.state; return s ? +s.n.toFixed(1) : 0' | grep -o '"v":-\?[0-9.]*' | cut -d: -f2)
  awk "BEGIN{exit !($n < $NSTART)}" && break
  sleep 0.5
done
echo "burst start n=$n $(date +%T.%N | cut -c1-12)"
for k in $(seq -w 1 $N); do
  t=$(date +%T.%N | cut -c1-12)
  shot "burst-$TAG-$k" >/dev/null
  info=$(ev 'const a=window.__chicago4d, s=a.walker.state, c=a.programWarm.counters; return {n:+s.n.toFixed(1), unreadHeld:c.unreadHeld??0, readHeld:c.readHeld??0, gaveUp:c.gaveUp}')
  echo "$k $t $info"
  sleep 0.25
done
