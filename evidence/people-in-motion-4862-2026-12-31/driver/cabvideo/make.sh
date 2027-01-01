#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
STRIDE=1 node replay.mjs >film.log 2>&1
node verify.cjs
node compose.cjs
ffprobe -v error -show_entries stream=codec_name,nb_frames,duration,pix_fmt,width,height,r_frame_rate Chicago_4D_Driver.mp4
ffmpeg -v error -y -ss 1.4 -i Chicago_4D_Driver.mp4 -frames:v 1 -vf scale=540:-2 sample.jpg
