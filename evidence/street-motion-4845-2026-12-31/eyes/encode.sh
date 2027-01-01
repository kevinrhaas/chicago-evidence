set -eu
ffmpeg -v error -y -framerate 24 -i before/f%02d.png -framerate 24 -i after/f%02d.png -filter_complex "
[0:v]crop=120:80:308:160,scale=720:480:flags=lanczos[a];
[1:v]crop=120:80:308:160,scale=720:480:flags=lanczos[b];
[a][b]vstack,pad=720:1280:0:160:color=0x10191f,
drawtext=font='DejaVu Sans\:style=Bold':fontsize=32:fontcolor=0xeff6f7:text='Chicago 4D    /    Reflected light':x=32:y=24,
drawtext=font='DejaVu Sans':fontsize=23:fontcolor=0xb6cbd0:text='Mary · LOD1   /   3 m   /   matched light and blink':x=32:y=76,
drawbox=x=0:y=145:w=720:h=7:color=0x60777f:t=fill,
drawbox=x=24:y=180:w=146:h=54:color=0x10191f@0.92:t=fill,
drawtext=font='DejaVu Sans\:style=Bold':fontsize=26:fontcolor=0xf0f1f2:text='BEFORE':x=42:y=197,
drawbox=x=24:y=660:w=130:h=54:color=0x10191f@0.92:t=fill,
drawtext=font='DejaVu Sans\:style=Bold':fontsize=26:fontcolor=0x8ce1c9:text='AFTER':x=42:y=677,
drawbox=x=0:y=1128:w=720:h=7:color=0x8ce1c9:t=fill,
drawtext=font='DejaVu Sans':fontsize=27:fontcolor=0xeff6f7:text='Watch the reflection along the lower lid.':x=32:y=1161,
drawtext=font='DejaVu Sans':fontsize=22:fontcolor=0xb6cbd0:text='WebGL study   /   6× crop   /   simulated lighting':x=32:y=1217,
loop=loop=2:size=52:start=0,format=yuv420p[out]
" -map '[out]' -an -c:v libx264 -preset fast -crf 15 -movflags +faststart chicago-4d-eye-light.mp4
ffmpeg -y -v error -i chicago-4d-eye-light.mp4 -vf 'scale=360:640' -frames:v 1 clip.jpg
ffprobe -v error -show_entries stream=width,height,nb_frames,duration,avg_frame_rate chicago-4d-eye-light.mp4
