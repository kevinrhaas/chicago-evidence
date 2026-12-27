#!/bin/zsh
# leg.sh metal|sw LEG [groups]
cd ~/Chicago4D/people-qa-1227/chicago/4d
O=~/Chicago4D/people-qa-1227-rig/out/$1${TAG:+-$TAG}; mkdir -p $O
RENDER=$1 node ~/Chicago4D/people-qa-1227-rig/shots.mjs --leg $2 --out $O ${3:+--groups $3} > $O/$2${3:+-$3}.log 2>&1
