"""Measure longitudinal drift of shared near-ground vertices at 0.20–0.40 s."""
import json
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
def sample(label):
    cap=json.loads((here.parent/'crowdflow'/f'{label}.json').read_text())
    poses=np.array(cap['xyz']).reshape(8,-1,3)
    def xyz(s):
        f=s['phase']*8
        a=int(f)
        v=(1-f+a)*poses[a]+(f-a)*poses[(a+1)%8]
        m=np.array(s['m']).reshape(4,4)
        return v@m[:3,:3]+m[3,:3]
    return np.stack([xyz(s) for s in cap['seq'][12:25]])
v=np.stack([sample(label) for label in ['before','after']])
common=np.max(v[:,:,:,1],axis=(0,1)) < .012
result=dict(startSeconds=.2,endSeconds=.4,maxHeightMm=12,vertices=np.where(common)[0].tolist())
for label,pts in zip(['before','after'],v):
    delta=1000*(pts[-1,common,0]-pts[0,common,0])
    result[label]=dict(signedDisplacementMm=delta.tolist(),medianMm=float(np.median(delta)))
print(result)
(here/'sole-displacements.json').write_text(json.dumps(result,indent=2))
