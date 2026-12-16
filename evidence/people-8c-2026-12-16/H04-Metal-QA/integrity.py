"""Validate the rendered files, preserving the full fixture's frame and pose cadence."""
import csv,hashlib,json,sys
from pathlib import Path
p=Path(__file__).resolve().parent
out=p/'QA'
runs=list(csv.DictReader((out/'replays.csv').open()))
evidence=[]
for run in runs:
 d=p/run['directory']
 recorded=json.loads((d/'measurement.json').read_text())
 hz=int(run['hz'])
 assert recorded['meta']['mode']=='metal'
 assert recorded['meta']['chromium']=='153.0.8010.12'
 assert recorded['visible']=='visible' and recorded['glError']==0
 assert recorded['errors']==[] and 'ANGLE Metal Renderer: Apple M5 Max' in recorded['gpu']
 control=json.loads((d/'complete.txt').read_text())
 assert control['controls']==['side','three-quarter','front','side']
 samples=[r for r in recorded['shots'] if .999999<=r['t']<=4.000001]
 assert len(samples)==int(run['frames'])==3*hz+1
 digest=hashlib.sha256()
 previous=None;repeats=0;bad_hud=0
 for i,sample in enumerate(samples):
  assert abs(sample['t']*hz-hz-i)<.00001
  if str(hz)+' Hz at 0.25×' not in sample['hud'] or 'side' not in sample['hud']:bad_hud+=1
  f=d/f'{i:04}.jpg'
  im=f.read_bytes()
  assert im[:2]==b'\xff\xd8' and im[-2:]==b'\xff\xd9'
  # Chrome's JPEG encoder stores the frame size in a baseline SOF segment.
  offset=im.find(b'\xff\xc0')
  assert offset>0 and int.from_bytes(im[offset+5:offset+7],'big')==460
  assert int.from_bytes(im[offset+7:offset+9],'big')==800
  if im==previous:repeats+=1
  previous=im;digest.update(im)
 evidence.append([run['asset'],hz,len(samples),repeats,bad_hud,digest.hexdigest()])
with (out/'capture-integrity.csv').open('w') as file:
 w=csv.writer(file)
 w.writerow(['asset','hz','jpeg_frames','adjacent_identical','missing_replay_label','sha256_concatenated_jpegs'])
 w.writerows(evidence)
print(len(evidence),'walks',sum(r[2] for r in evidence),'JPEG frames,',sum(r[3] for r in evidence),'adjacent duplicates,',sum(r[4] for r in evidence),'missed labels')
