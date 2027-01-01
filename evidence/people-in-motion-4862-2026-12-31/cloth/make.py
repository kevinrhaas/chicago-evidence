"""Compose the matched WebGL skirt captures. Run with python hemvideo/make.py."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json,subprocess
here=Path(__file__).resolve().parent
root=here.parent/'fabriclab'
out=here/'Chicago_4D_Hem.mp4'
meas={}
for line in (root/'proof.log').read_text().splitlines():
    if not line.startswith('proof/'): continue
    key,t,d=line.split()
    meas[key.split('/')[1],int(t)]=json.loads(d)['d'][0]
assert round(meas['before',216],3)==.619 and round(meas['after',216],3)==2.470
fonts=Path('/usr/share/fonts/truetype/artifacts/inter')
def font(n,b=True):
    return ImageFont.truetype(str(fonts/('Inter_700Bold.ttf' if b else 'Inter_400Regular.ttf')),n)
title=font(38); sub=font(27); label=font(32); detail=font(27,False); value=font(34); small=font(25,False)
ink='#101b23'; white='#f4f8fa'; dim='#cbdae5'; gold='#ffce9c'; teal='#87e7d4'
w,h=864,1536
def frame(t,detail_pass):
    pic=Image.new('RGB',(w,h),ink)
    d=ImageDraw.Draw(pic)
    def tx(pos,text,f,c=white,a='lm'):
        d.text(pos,text,font=f,fill=c,anchor=a)
    tx((30,40),'1904   /   Mary stops walking',title)
    tx((834,40),'T-4862',sub,dim,'rm')
    close=detail_pass
    held=close and t==216
    tx((30,95),'Hem close-up' if close else 'Full skirt',detail,dim)
    time=round((t-180)*1000/120)
    state='Walking' if t<180 else 'Stop' if t==180 else f'{time:,} ms after stop'
    tx((834,95),state,sub,teal if time>=0 else dim,'rm')
    # Positive sway extends right, on the same fixed scale in both bands.
    for j,(side,col) in enumerate([('before',gold),('after',teal)]):
        y=128+j*664
        d.rectangle((0,y,w-1,y+79),fill='#1b2d39')
        tx((30,y+39),side.upper(),label,col)
        v=meas[side,t]
        zx=264
        d.rounded_rectangle((194,y+35,514,y+45),radius=5,fill='#415360')
        dx=round(v*96)
        d.rectangle((min(zx,zx+dx),y+35,max(zx,zx+dx),y+45),fill=col)
        d.line((zx,y+26,zx,y+54),fill=white,width=2)
        tx((546,y+39),'Front sway',detail,dim)
        tx((834,y+39),f'{abs(v):.3f}°' if v>=0 else f'−{abs(v):.3f}°',value,col,'rm')
        raw=Image.open(root/'proof'/side/f'{t}.png').convert('RGB')
        assert raw.size==(768,535)
        box=(373,299,697,518) if close else (0,8,768,527)
        panel=raw.resize((w,584),Image.Resampling.LANCZOS,box)
        pic.paste(panel,(0,y+80))
        if held:
            # The rightmost edge of the dark skirt in the original "before"
            # frame is column 572. Show its boundary on both zoomed frames.
            x=round((573-box[0])*w/(box[2]-box[0]))
            for py in range(y+257,y+590,17):
                d.line((x,py,x,py+9),fill='#273742',width=5)
                d.line((x,py,x,py+9),fill='#ffffff',width=2)
            d.line((x+2,y+257,x+34,y+257),fill=ink,width=2)
            tx((x+45,y+255),'Before',sub,ink)
            tx((x+45,y+290),'hem position',detail,ink)
    tx((30,1495),'Controlled WebGL render   /   120 Hz simulation',small,dim)
    tx((834,1495),'Paused' if held else '⅓ speed' if close else 'Real time',sub,teal,'rm')
    return pic
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','864x1536','-r','30','-i','-','-an','-c:v','libx264','-threads','4','-crf','14','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for close in [False,True]:
    for t in range(144,325,4):
        b=frame(t,close).tobytes()
        for _ in range(1 if not close else 48 if t==216 else 3):
            p.stdin.write(b)
p.stdin.close()
assert p.wait()==0
subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height,pix_fmt,nb_frames,duration,avg_frame_rate,codec_name',str(out)],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(out),'-vf',r'select=eq(n\,0)+eq(n\,73)+eq(n\,124)+eq(n\,228),scale=360:640,tile=4x1','-frames:v','1',str(here/'qa.png')],check=True)
