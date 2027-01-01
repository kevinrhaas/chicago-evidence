#!/bin/bash
set -euo pipefail
cd evidence
B=/usr/share/fonts/truetype/artifacts/inter/Inter_700Bold.ttf
M=/usr/share/fonts/truetype/artifacts/inter/Inter_400Regular.ttf
filter="[0:v]pad=864:748:0:68:color=0x142636,drawtext=fontfile=$B:fontsize=30:fontcolor=0xffc588:x=30:y=22:text='BEFORE',drawtext=fontfile=$M:fontsize=31:fontcolor=0xfafbf9:x=w-tw-30:y=21:text='Tail moves rigidly with the body'[a];
[1:v]pad=864:788:0:68:color=0x142636,drawtext=fontfile=$B:fontsize=30:fontcolor=0x8ce1ce:x=30:y=22:text='AFTER',drawtext=fontfile=$M:fontsize=31:fontcolor=0xfafbf9:x=w-tw-30:y=21:text='Dock leads, tip follows',drawtext=fontfile=$M:fontsize=22:fontcolor=0xe8eef2:x=(w-tw)/2:y=759:text='Chicago 1904    ·    Isolated rider and street    ·    Half speed'[b];
[a][b]vstack=inputs=2[out]"
ffmpeg -loglevel error -y -framerate 12 -i animation/before-%03d.png -framerate 12 -i animation/after-%03d.png -filter_complex "$filter" -map '[out]' -c:v libx264 -preset fast -crf 16 -threads 4 -pix_fmt yuv420p -movflags +faststart Chicago_4D_Tail.mp4
ffmpeg -loglevel error -y -ss 3.5 -i Chicago_4D_Tail.mp4 -frames:v 1 Chicago_4D_Tail.png
convert Chicago_4D_Tail.png -resize 432x768 ../poster.jpg
cp animation/before-042.png before.png
cp animation/after-042.png after.png
ffprobe -v quiet -select_streams v:0 -show_entries stream=width,height,nb_frames,duration,r_frame_rate Chicago_4D_Tail.mp4