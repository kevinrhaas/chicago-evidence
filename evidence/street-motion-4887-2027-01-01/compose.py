"""Chicago 4D. Composite matched 864x520 WebGL captures, preserving pixels and source cadence."""
import subprocess as sp,json,os,functools,bisect
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
def load(p):return json.loads(Path(p).read_text())
D='#0b1821';P='#132734';W='#f4f4ec';M='#a6bdc7';A='#ffbb89';B='#55e5c7'
@functools.lru_cache(None)
def font(sz,face=0):
    f=['dm-sans/DMSans_700Bold','dm-sans/DMSans_400Regular','dm-mono/DMMono_400Regular'][face]
    return ImageFont.truetype('/usr/share/fonts/truetype/artifacts/'+f+'.ttf',sz)
def chapter(i):
    tag=['flag','smoke','wheel'][i]
    root=['flagshot','stackqa','wheelshot'][i]
    rows=load(root+'/frames.json')['rows']
    tt=[]
    def part(start,stop,step,label):
        for n in range(start,stop,step if step>0 else 1):
            tt.extend([(n,label)]*max(1,-step))
    hold='HELD FRAME'
    if i==0:
        part(0,90,1,'REAL TIME')
        part(6,15,-4,'1/4 SPEED')
        tt+=[(15,hold)]*63
        part(16,39,-4,'1/4 SPEED')
    elif i==1:
        part(0,77,-2,'15 m/s')
        part(31,57,-2,'REPLAY')
        tt+=[(57,hold)]*65
        part(58,77,-2,'REPLAY')
    else:
        part(0,91,2,'REAL TIME')
        part(0,18,-2,'1/4 SPEED')
        tt+=[(18,hold)]*60
        part(19,91,-2,'1/4 SPEED')
    # Each video gets a transparent data overlay. FFmpeg composites the two
    # original WebGL sequences at their native dimensions under the overlay.
    def graph(j,side):
        return (113+int(602*j/(len(rows)-1)),1470-int(89*rows[j][side]/[64,.8,40][i]))
    def draw(j,label):
        im=Image.new('RGBA',(864,1536),D);d=ImageDraw.Draw(im)
        def txt(x,y,s,c=W,sz=26,ft=0,a='lm'):
            ff=font(sz,ft)
            assert ff.getlength(s)<824,(s,ff.getlength(s))
            d.text((x,y),s,font=ff,fill=c,anchor=a)
        row=rows[j];held=label==hold
        txt(30,33,'CHICAGO 4D   /   STREET MOTION',B,21,2)
        txt(833,33,str(i+1).zfill(2)+'   /   03',M,21,2,'rm')
        txt(28,90,['A change of wind','Smoke in the distance','At the reins'][i],W,46)
        txt(834,91,label,A if held else W,23,2,'rm')
        txt(30,146,['1835    A 64° wind shift   /   Full detail, 5 m/s','1871    Rolling mill   /   Light detail, smoke paused','1904    Prairie Avenue brougham   /   Steering at rest'][i],M,25,1)
        for k,side in enumerate(['before','after']):
            y=182+k*578;c=[A,B][k]
            d.rectangle((0,y,864,y+57),fill=P)
            d.rectangle((0,y,8,y+57),fill=c)
            txt(30,y+30,side.upper(),c,25)
            v=row[side]
            s=[f'Flag turn   {v:.1f}°',f'Peak puff opacity   {100*v:.1f}%',f'Wheel roll since start   {v:.1f}°'][i]
            txt(834,y+30,s,W,23,2,'rm')
            d.rectangle((0,y+58,863,y+577),fill=(0,0,0,0))
        for yy in [1381,1426,1470]:d.line((113,yy,715,yy),fill='#28404b',width=2)
        txt(28,1383,['64°','80%','40°'][i],M,19,2)
        txt(28,1470,['0°','0%','0°'][i],M,19,2)
        x=graph(j,'before')[0];d.line((x,1375,x,1476),fill=W,width=2)
        for side,c in [('before',A),('after',B)]:
            pts=[graph(z,side) for z in range(len(rows))]
            d.line(pts,c,4,joint='curve');x,y=pts[j]
            d.ellipse((x-8,y-8,x+8,y+8),fill=c,outline=D,width=2)
        cur=f'{j/30:.2f} s' if i==0 else f'{row["m"]} m' if i==1 else f'{row["steer"]:+.1f}°'
        txt(838,1425,cur,W,22,2,'rm')
        caption=['Watch the free edge as the wind turns.','Watch the plume as the camera moves away.','Follow the spokes against the paving stones.'][i]
        if held: caption=['In the first frame the flag turns 8.2° instead of 64°.','At 513 m, the original plume is still at full strength.','The wheel now rolls as its hub moves across the ground.'][i]
        txt(432,1510,caption,W,24,0,'mm')
        return im
    if os.environ.get('PREVIEW'):
        tt=[( [15,57,18][i],hold)]
    args=['ffmpeg','-loglevel','error','-y']
    for side in ['before','after']:
        folder=Path('seq')/tag/side;folder.mkdir(parents=True,exist_ok=True)
        for k,(j,_) in enumerate(tt):
            dest=folder/(str(k)+'.png')
            if dest.is_symlink():dest.unlink()
            dest.symlink_to((Path(root)/side/(str(j)+'.png')).resolve())
        args+=['-threads','2','-framerate','30','-i',str(folder/'%d.png')]
    args+=['-f','rawvideo','-s','864x1536','-pix_fmt','rgba','-r','30','-i','-','-filter_complex_threads','2','-filter_complex','[0:v]pad=864:1536:0:240[x];[x][1:v]overlay=0:818:format=rgb[y];[y][2:v]overlay=0:0:format=rgb:shortest=1[out]','-map','[out]','-an']
    if os.environ.get('PREVIEW'):args+=['-frames:v','1',tag+'-preview.png']
    else:args+=['-c:v','libx264','-preset','veryfast','-threads','5','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',f'proof/{tag}.mp4']
    enc=sp.Popen(args,stdin=sp.PIPE); prev=None
    for token in tt:
        if token!=prev: raw=draw(*token).tobytes();prev=token
        enc.stdin.write(raw)
    enc.stdin.close();assert enc.wait()==0;print(tag,len(tt))
for k in range(3):chapter(k)
