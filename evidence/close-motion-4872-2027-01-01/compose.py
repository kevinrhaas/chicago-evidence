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
@functools.lru_cache(144)
def img(path):
    im=Image.open(path).convert('RGB');assert im.size==(864,520);return im
def timeline(rows,key,kind):
    # One continuous viewing, then a slower replay with a single held moment.
    out=[]
    times=[r[key] for r in rows]
    def section(start,end,n,label):
        for i in range(n):
            t=start+(end-start)*i/n
            out.append((max(0,bisect.bisect_right(times,t)-1),label))
    if kind==0:
        section(228,274,92,'REAL TIME')
        section(245,251,48,'1/4 SPEED')
        section(251,251,62,'HELD FRAME')
        section(252,260,64,'1/4 SPEED')
    elif kind==1:
        section(1,83,82,'1/4 SPEED')
        section(26,42,64,'1/16 SPEED')
        section(42,42,50,'HELD FRAME')
        section(43,63,80,'1/16 SPEED')
    else:
        section(0,43,86,'1/8 SPEED')
        section(0,12,48,'1/16 SPEED')
        section(12,12,60,'HELD FRAME')
        section(13,34,84,'1/16 SPEED')
    return out
def chapter(i):
    tag=['lip','hem','hair'][i]
    rows=[lambda:load('lipfix/speech.json')['samples'],lambda:load('hemshot/frames.json')['rows'],lambda:load('hairshot/frames.json')['rows']][i]()
    key=['frame','tick','frame'][i];time=timeline(rows,key,i)
    def val(r,side):return r[side][0] if i==0 else r[side]['travel_mm' if i==1 else 'tip_mm']
    steps=[x[key] for x in rows]
    target=[251,42,12][i]
    def graph(j,side):
        v=val(rows[j],side)
        return (105+int(620*(steps[j]-steps[0])/(steps[-1]-steps[0])),1471-int(88*min(1,max(0,(v-[0,-36,-2.1][i])/[12,36,2.1][i]))))
    def draw(j,label):
        im=Image.new('RGB',(864,1536),D);d=ImageDraw.Draw(im)
        def txt(x,y,s,c=W,sz=26,ft=0,a='lm'):
            ff=font(sz,ft)
            assert ff.getlength(s)<864,(s,ff.getlength(s))
            d.text((x,y),s,font=ff,fill=c,anchor=a)
        row=rows[j];num=row[key];held=label=='HELD FRAME'
        txt(30,33,'CHICAGO 4D   /   MOTION STUDIES',B,21,2)
        txt(833,33,str(i+1).zfill(2)+'   /   03',M,21,2,'rm')
        txt(28,90,['The missing “M”','A hitch in the hem','Hair after a stop'][i],W,48)
        txt(834,91,label,A if held else W,23,2,'rm')
        txt(30,146,['1904    Mary Reynolds   /   15 fps speech sample','1904    Frances Glessner   /   Uneven frame timing','1835    Otis Bardwell   /   120 fps close-up'][i],M,25,1)
        for k,side in enumerate(['before','after']):
            y=182+k*578;c=[A,B][k]
            d.rectangle((0,y,864,y+57),fill=P)
            d.rectangle((0,y,8,y+57),fill=c)
            txt(30,y+30,side.upper(),c,25)
            if i==0: s=f'Jaw opening   {val(row,side):.2f}°'
            if i==1: s=f'Frame movement   {abs(row[side]["step_mm"]):.2f} mm'
            if i==2: s=f'Tip offset   {abs(val(row,side)):.3f} mm'
            txt(834,y+30,s,W,23,2,'rm')
            im.paste(img(f'{tag}shot/{side}/{num}.png'),(0,y+58))
        # Pair of trajectories, common projection and a time cursor.
        for yy in [1383,1427,1471]:d.line((105,yy,725,yy),fill='#28404b',width=2)
        txt(28,1385,['12°','0','0'][i],M,19,2)
        txt(28,1470,['0°','−36','−2.1'][i],M,19,2)
        x=graph(j,'before')[0];d.line((x,1375,x,1476),fill=W,width=2)
        for side,c in [('before',A),('after',B)]:
            pts=[graph(z,side) for z in range(len(rows))]
            d.line(pts,c,4,joint='curve');x,y=pts[j]
            d.ellipse((x-8,y-8,x+8,y+8),fill=c,outline=D,width=2)
        timepos=f'{row["t"]:.2f}s' if i==0 else f'{row["ms"]:.0f}ms'
        txt(838,1425,timepos,W,22,2,'rm')
        caption=['The lips should meet for the M sound.','Watch the front edge on the right.','Watch the ends of the strands on the left.'][i]
        if i: txt(28,1426,'mm',M,18,2)
        if held: caption=['Only this frame changes in the 46-frame clip.','In 8.3 ms the edge jumped 19 pixels. Now it stays still.','At 100 ms the tip matches the 30 fps reference.'][i]
        txt(432,1510,caption,W,24,0,'mm')
        return im
    if os.environ.get('PREVIEW'):
        draw(steps.index(target),'HELD FRAME').resize((324,576)).save('/tmp/'+tag+'.png')
        return
    enc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','864x1536','-pix_fmt','rgb24','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-threads','4','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',f'proof/{tag}.mp4'],stdin=sp.PIPE)
    prev=None
    for token in time:
        if prev!=token: raw=draw(*token).tobytes();prev=token
        enc.stdin.write(raw)
    enc.stdin.close();assert enc.wait()==0;print(tag,len(time))
for k in range(3):chapter(k)
