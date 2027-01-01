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
    tag=['rim','bend'][i]
    root=['rimshot','bendshot'][i]
    rows=load(root+'/frames.json')['rows']
    hz=[24,20][i]
    peak=[85,21][i]
    tt=[]
    hold='HELD FRAME'
    def part(start,end,speed,label):
        for k in range(round((end-start)*24/(speed*hz))):
            tt.append((min(end-1,start+int(k*speed*hz/24)),label))
    part(0,len(rows),1,'REAL TIME')
    part([60,10][i],peak,.25,'1/4 SPEED')
    tt+=[(peak,hold)]*58
    part(peak+1,[102,42][i],.25,'1/4 SPEED')
    # Each video gets a transparent data overlay. FFmpeg composites the two
    # original WebGL sequences at their native dimensions under the overlay.
    def graph(j,side):
        return (113+int(602*j/(len(rows)-1)),1470-int(89*rows[j][side]/[120,1.5][i]))
    def draw(j,label):
        im=Image.new('RGBA',(864,1536),D);d=ImageDraw.Draw(im)
        def txt(x,y,s,c=W,sz=26,ft=0,a='lm'):
            ff=font(sz,ft)
            assert ff.getlength(s)<824,(s,ff.getlength(s))
            d.text((x,y),s,font=ff,fill=c,anchor=a)
        row=rows[j];held=label==hold
        txt(30,33,'CHICAGO 4D   /   MOTION STUDIES',B,21,2)
        txt(833,33,str(i+1).zfill(2)+'   /   02',M,21,2,'rm')
        txt(28,90,['At the chimney rim','Entering the bend'][i],W,46)
        txt(834,91,label,A if held else W,23,2,'rm')
        txt(30,146,['1871    North Chicago Rolling Mill   /   Light detail','1904    Prairie Avenue brougham   /   Right front wheel'][i],M,25,1)
        for k,side in enumerate(['before','after']):
            y=182+k*578;c=[A,B][k]
            d.rectangle((0,y,864,y+57),fill=P)
            d.rectangle((0,y,8,y+57),fill=c)
            txt(30,y+30,side.upper(),c,25)
            v=row[side]
            s=[f'Gap above rim   {v:.0f} px',f'Road arc error   {v:.2f} mm'][i]
            txt(834,y+30,s,W,23,2,'rm')
            d.rectangle((0,y+58,863,y+577),fill=(0,0,0,0))
        for yy in [1381,1426,1470]:d.line((113,yy,715,yy),fill='#28404b',width=2)
        txt(28,1383,['120 px','1.5 mm'][i],M,19,2)
        txt(28,1470,['0 px','0 mm'][i],M,19,2)
        x=graph(j,'before')[0];d.line((x,1375,x,1476),fill=W,width=2)
        for side,c in [('before',A),('after',B)]:
            pts=[graph(z,side) for z in range(len(rows))]
            d.line(pts,c,4,joint='curve');x,y=pts[j]
            d.ellipse((x-8,y-8,x+8,y+8),fill=c,outline=D,width=2)
        cur=f'{j/hz:.2f} s'
        txt(838,1425,cur,W,22,2,'rm')
        caption=['Watch the space above the chimney as smoke rises.','Watch the graph as the wheel leaves the straight.'][i]
        if held: caption=['The 111-pixel gap above the chimney is gone.','One step covers 3 cm of straight road and 3.5 cm of bend.'][i]
        txt(432,1510,caption,W,24,0,'mm')
        return im
    if os.environ.get('PREVIEW'):
        tt=[( peak,hold)]
    args=['ffmpeg','-loglevel','error','-y']
    for side in ['before','after']:
        folder=Path('followseq')/tag/side;folder.mkdir(parents=True,exist_ok=True)
        for k,(j,_) in enumerate(tt):
            dest=folder/(str(k)+'.png')
            if dest.is_symlink():dest.unlink()
            dest.symlink_to((Path(root)/side/(str(j)+'.png')).resolve())
        args+=['-threads','2','-framerate','24','-i',str(folder/'%d.png')]
    args+=['-f','rawvideo','-s','864x1536','-pix_fmt','rgba','-r','24','-i','-','-filter_complex_threads','2','-filter_complex','[0:v]pad=864:1536:0:240[x];[x][1:v]overlay=0:818:format=rgb[y];[y][2:v]overlay=0:0:format=rgb:shortest=1[out]','-map','[out]','-an']
    if os.environ.get('PREVIEW'):args+=['-frames:v','1',tag+'-preview.png']
    else:args+=['-c:v','libx264','-preset','veryfast','-threads','5','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',f'follow/{tag}.mp4']
    enc=sp.Popen(args,stdin=sp.PIPE); prev=None
    for token in tt:
        if token!=prev: raw=draw(*token).tobytes();prev=token
        enc.stdin.write(raw)
    enc.stdin.close();assert enc.wait()==0;print(tag,len(tt))
for k in range(2):chapter(k)
