"""Validate the matched 120 Hz head-locked capture against the CPU replay."""
import json
from pathlib import Path
from PIL import Image
from numpy import asarray, count_nonzero, abs, array_equal
rows=json.load(open('frames.json'))['rows']
baseline=next(r for r in json.load(open('../hairfix/results.json'))['rows'] if r['hz']==120)
def frame(side,i):
    im=Image.open(Path(side)/(str(i)+'.png'))
    assert im.size==(864,520)
    return asarray(im.convert('RGB'),dtype='int16')
assert len(rows)==43 and rows[-1]['ms']==350
n=0
for i,r in enumerate(rows):
    pair=[frame(label,i) for label in ('before','after')]
    for k in ('before','after'):
        s=next(e for e in baseline[k] if e['ms']==r['ms'])
        # Projection of positive rebound differs at different normals.
        assert abs(r[k]['tip_mm']-s['tip_mm'])<=(0 if s['tip_mm']<=0 else .01)
    assert r['before']['calls']==r['after']['calls'] and r['before']['tris']==r['after']['tris']
    assert array_equal(pair[0][:,:125,:],pair[1][:,:125,:])
    assert array_equal(pair[0][:,-60:,:],pair[1][:,-60:,:])
    diff=abs(pair[0]-pair[1]).max(axis=-1)
    if i in (0,1,8,12,24,36,42):
        print(i, r['ms'], r['before']['tip_mm'],r['after']['tip_mm'],count_nonzero(diff>5))
    if i in [0,8,12,42]:
        xs=[int((arr[345,:,0]<175).nonzero()[0][0]) for arr in pair]
        print('  leftmost dark edge at row 345 in pixels, before and after',xs)
    if i<2:assert diff.max()==0
    if diff.max()>0:n+=1
assert n>30
print('PASS 43 pairs match CPU motion, same rendering budgets and static control regions.')
