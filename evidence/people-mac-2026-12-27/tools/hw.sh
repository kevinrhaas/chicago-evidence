#!/bin/zsh
# hw.sh JOB : one hardware check; run through the Mac's slot queue
R=<rig>; O=$R/hw; cd <repo>/chicago/4d
echo "load before: $(sysctl -n vm.loadavg)"; pmset -g therm | tail -2
case $1 in
 route-*) node $R/routes.mjs ${1#route-} $O ;;
 h07p) node tools/measure_people_ready.mjs --seconds 62 --out $O/h07p ;;
 h07a) REAL_GPU=1 ROAM=after QA_DESKTOP=1 OUT=$O/h07a node tools/probe_roam_people_1871.mjs ;;
 cpu) node tools/qa_people_motion_cpu.mjs --check ;;
 h34) REAL_GPU=1 node --import $R/metal.mjs tools/qa_crowd_pan_follow.mjs --out $O/h34 ;;
 h44-*) QA_SCENE=1904 QA_JAUNTS=glessner-household-tour QA_STOPS=1,2 QA_OUT=$O/$1 node --import $R/metal.mjs tools/qa_people_motion_t3553.mjs ;;
esac; rc=$?
echo "load after: $(sysctl -n vm.loadavg) rc $rc"
