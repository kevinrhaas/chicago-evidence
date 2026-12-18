#!/bin/bash
# shoot33.sh CTL NAME — the 1933 wardrobe comparison: Midway at 12:30 on 1 July 1933, the crowd
# stepped a fixed 240 frames then held, close shots of the nearest visitors and one wide.
CTL=$1; NAME=$2; cd "$(dirname "$0")"
./j.py $CTL '{"type":"eval","js":"api.setAnimationHold(false); api.setHeldStreets?.(false); await api.timeOfDay.set(\"12:30\",{date:\"1933-07-01\"}); api.nameCards?.setShown?.(false); api.targetTag?.setTagShown?.(false); await api.setUltra(true); api.setFly(true); api.walker.teleport({local_e:2215,local_n:-4455,altitude_m:1.7,yaw_deg:170,pitch_deg:-4}); for(let i=0;i<240;i++){ api.step(); if(i%20===0) await new Promise(r=>setTimeout(r,0)); } api.weather.refresh(); api.setAnimationHold(true); api.setHeldStreets?.(true); for(let i=0;i<60;i++){ api.step(); await new Promise(r=>setTimeout(r,30)); } return api.heldStreetsPending?.()"}'
P=$(python3 /private/tmp/claude-501/s/638489471141/scratchpad/close.py $CTL x 2215 -4455)
echo "$P" > $CTL/out/$NAME-poses.json
python3 stills.py $CTL $NAME "$P" 30
