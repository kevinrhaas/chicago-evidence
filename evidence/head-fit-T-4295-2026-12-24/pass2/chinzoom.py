import json,sys,math
from PIL import Image, ImageDraw
R='/home/user/chicago/chicago/4d/'
out=sys.argv[1]; ps=sys.argv[2:]
S=json.load(open('/tmp/h09b/signed.json')); MP=json.load(open('/tmp/h09/mp.json'))
tiles=[]
for p in ps:
    pr=json.load(open(R+f'data/humans/variation/portraits/{p}.json'))
    im=Image.open(f'/tmp/h09/{p}_crop.png').convert('RGB')
    M={m['landmark']:m for m in pr['marks']}
    h=M['menton']['y']-M['nose_tip']['y']
    cx=(M['menton']['x']+M['subnasale']['x'])/2
    box=[int(cx-0.75*h),int(M['nose_tip']['y']-0.15*h),int(cx+0.75*h),int(M['menton']['y']+0.3*h)]
    t=im.crop(box); s=560/t.width; t=t.resize((560,int(t.height*s)),Image.LANCZOS)
    d=ImageDraw.Draw(t)
    r=S.get(p)
    for n,(x,y) in zip(r['names'],r['proj']):
        X=(x-box[0])*s; Y=(y-box[1])*s; d.line([X-4,Y,X+4,Y],fill=(255,40,40)); d.line([X,Y-4,X,Y+4],fill=(255,40,40))
    for k,m in M.items():
        x=(m['x']-box[0])*s; y=(m['y']-box[1])*s
        d.ellipse([x-3,y-3,x+3,y+3],outline=(255,230,0))
    for k,v in MP.get(p,{}).items():
        x=(v['mp'][0]-box[0])*s; y=(v['mp'][1]-box[1])*s
        d.rectangle([x-3,y-3,x+3,y+3],outline=(255,60,255))
    for g in range(math.ceil(box[0]/20)*20,box[2],20):
        X=(g-box[0])*s; d.line([X,0,X,5 if g%100 else 12],fill=(0,255,255))
        if g%100==0: d.text((X+2,12),str(g),fill=(0,255,255))
    for g in range(math.ceil(box[1]/20)*20,box[3],20):
        Y=(g-box[1])*s; d.line([0,Y,5 if g%100 else 12,Y],fill=(0,255,255))
        if g%100==0: d.text((14,Y-5),str(g),fill=(0,255,255))
    d.text((3,t.height-12),p,fill=(255,0,255))
    tiles.append(t)
H=max(t.height for t in tiles)
Sh=Image.new('RGB',(560*len(tiles),H))
for i,t in enumerate(tiles): Sh.paste(t,(i*560,0))
Sh.save(out,quality=92); print(Sh.size)
