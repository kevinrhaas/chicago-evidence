import json,sys
import numpy as np
from PIL import Image
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
R='/home/user/chicago/chicago/4d/'
opt=vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path='/tmp/h09/face_landmarker.task'),num_faces=1)
det=vision.FaceLandmarker.create_from_options(opt)
study={h['person']:h for h in json.load(open(R+'data/humans/studies/head_fit_views_h09.json'))['heads']}
MAP={'nose_tip':[1],'subnasale':[2],'stomion':[13,14],'menton':[152],'nasion':[168],'pupil_r':[468],'pupil_l':[473]}
out={}
for p in [l.strip() for l in open('/tmp/h09/people.txt')]:
    pr=json.load(open(R+f'data/humans/variation/portraits/{p}.json'))
    c=pr['crop_px']; f=pr['card'].get('portrait_from_scan_px') or c
    im=Image.open(R+f'assets/humans/web/portraits/{p}_portrait.jpg').convert('RGB')
    big=im.resize((im.width*2,im.height*2),Image.LANCZOS)
    res=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.asarray(big)))
    if not res.face_landmarks: print(p,'NO FACE'); continue
    L=res.face_landmarks[0]
    sx=(f[2]-f[0])/big.width; sy=(f[3]-f[1])/big.height
    def pt(ids): return [sum(L[i].x for i in ids)/len(ids)*big.width*sx+f[0]-c[0], sum(L[i].y for i in ids)/len(ids)*big.height*sy+f[1]-c[1]]
    h=study[p]; hw=h['head_width_m']*h['views']['front']['px_per_m']
    row={}
    for m in pr['marks']:
        k=m['landmark']
        if k in MAP:
            q=pt(MAP[k]); dx=q[0]-m['x']; dy=q[1]-m['y']
            row[k]={'mp':[round(q[0],1),round(q[1],1)],'mark':[m['x'],m['y']],'d_pct':round((dx*dx+dy*dy)**.5/hw*100,1),'dy_pct':round(dy/hw*100,1),'sigma_pct':round(m['sigma_px']/hw*100,1)}
    out[p]=row
    print(p[7:34].ljust(28),' '.join(f"{k[:4]}:{v['d_pct']}({v['dy_pct']:+})" for k,v in row.items()))
json.dump(out,open('/tmp/h09/mp.json','w'),indent=1)
