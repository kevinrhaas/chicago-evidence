#!/bin/bash
set -eo pipefail
B=/usr/share/fonts/truetype/artifacts/inter/Inter_700Bold.ttf
M=/usr/share/fonts/truetype/artifacts/inter/Inter_400Regular.ttf
ffmpeg -y -v error -framerate 15 -start_number 96 -i before/%d.png -framerate 15 -start_number 96 -i after/%d.png -filter_complex "
[0:v]crop=768:534:0:0,pad=768:602:0:68:color=0x192834,drawtext=fontfile=$B:fontsize=27:x=26:y=22:fontcolor=0xffce9c:text='BEFORE',drawtext=fontfile=$M:fontsize=26:x=w-tw-26:y=23:fontcolor=white:text='153 mm on the restart frame'[b];
[1:v]crop=768:534:0:0,pad=768:602:0:68:color=0x192834,drawtext=fontfile=$B:fontsize=27:x=26:y=22:fontcolor=0x83e3cf:text='AFTER',drawtext=fontfile=$M:fontsize=26:x=w-tw-26:y=23:fontcolor=white:text='3 mm on the restart frame'[a];
[b][a]vstack,pad=768:1366:0:83:color=0x0f1921,
drawtext=fontfile=$B:fontsize=29:x=26:y=27:fontcolor=white:text='1835    /    A pause in the stride',
drawtext=fontfile=$B:fontsize=22:x=w-tw-28:y=29:fontcolor=0x91e5d8:text='RESTART':enable='between(n,22,27)',
drawtext=fontfile=$M:fontsize=23:x=(w-tw)/2:y=h-52:fontcolor=0xc4d9e7:text='Wrist travel relative to shoulder    /    WebGL    /    ¼ speed',
loop=loop=1:size=54:start=0,format=yuv420p[out]
" -map '[out]' -c:v libx264 -crf 15 -preset veryfast -movflags +faststart -an Chicago_4D_Stride.mp4
ffmpeg -v error -y -ss 1.50 -i Chicago_4D_Stride.mp4 -frames:v 1 -vf scale=400:-2 sample.jpg
ffprobe -v error -show_entries stream=nb_frames,duration,pix_fmt,width,height Chicago_4D_Stride.mp4
