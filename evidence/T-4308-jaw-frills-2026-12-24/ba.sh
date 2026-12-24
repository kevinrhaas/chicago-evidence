#!/bin/bash
# usage: ba.sh <name> <asset> <lod> <w> <h> <poses> <views> <zoom>   (AIM/HIDE env pass through)
set -e
R=/home/user/chicago
FILES="chicago/4d/renderers/web/js/human-collar.js chicago/4d/renderers/web/js/human-trim.js"
mkdir -p /tmp/shots/keep
for f in $FILES; do cp $R/$f /tmp/shots/keep/$(basename $f); (cd $R && git show origin/dev:$f > $f); done
rm -rf /tmp/shots/$1-b /tmp/shots/$1-a
node /tmp/shots/shots.mjs /tmp/shots/$1-b $2 $3 $4 $5 $6 $7 $8 > /dev/null || true
for f in $FILES; do cp /tmp/shots/keep/$(basename $f) $R/$f; done
node /tmp/shots/shots.mjs /tmp/shots/$1-a $2 $3 $4 $5 $6 $7 $8 > /dev/null
python3 - "$1" <<'PY'
import glob,sys,os
from PIL import Image
n=sys.argv[1]
fs=sorted(glob.glob(f'/tmp/shots/{n}-b/*.png'))
rows=[(Image.open(f),Image.open(f.replace(f'{n}-b',f'{n}-a'))) for f in fs]
w,h=rows[0][0].size
o=Image.new('RGB',(w*len(rows),h*2))
for k,(b,a) in enumerate(rows): o.paste(b,(k*w,0)); o.paste(a,(k*w,h))
o.save(f'/tmp/shots/{n}.jpg',quality=88)
print(f'/tmp/shots/{n}.jpg', [os.path.basename(f) for f in fs])
PY
