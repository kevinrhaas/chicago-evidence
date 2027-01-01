from PIL import Image,ImageDraw,ImageFont,ImageChops
import subprocess
import numpy as np
D='/usr/share/fonts/truetype/artifacts/inter/Inter_'
def font(n,b=False):return ImageFont.truetype(D+('700Bold' if b else '400Regular')+'.ttf',n)
bgs='#111f29'
light='#e7edf0'
muted='#afc4ce'
warm='#ffcb83'
cool='#88ead1'
W,H=864,1536
proc=subprocess.Popen('ffmpeg -v error -y -f rawvideo -s 864x1536 -pix_fmt rgb24 -r 30 -i - -an -c:v libx264 -threads 4 -crf 15 -pix_fmt yuv420p -preset veryfast -movflags +faststart Chicago_4D_Blink.mp4'.split(),stdin=subprocess.PIPE)
got=[]
for zoom in [False,True]:
 for i in range(1270,1287):
  x=Image.new('RGB',(W,H),bgs);g=ImageDraw.Draw(x)
  def txt(x,y,content,size,color=light,bold=False):g.text((x,y),content,font=font(size,bold),fill=color)
  txt(32,23,'CHICAGO  4D    /    1904',24,cool,True)
  txt(32,65,'A blink between frames',46,light,True)
  txt(32,136,'One eye enlarged   /   Paused at peak closure' if zoom else 'Uneven animation timing   /   Quarter speed',28,muted)
  origs=[]
  for cap,k,y,c in [('BEFORE','before',206,warm),('AFTER','after',776,cool)]:
   h=Image.open(f'{k}/{i}.png').convert('RGB');origs.append(np.asarray(h,dtype=int))
   if zoom:h=h.crop((544,198,864,378))
   g.rectangle((0,y,864,y+3),fill=c)
   txt(32,y+14,cap,28,c,True)
   if zoom and i==1278:txt(376,y+14,'Gap between the eyelids' if k=='before' else 'Eyelids meet',27,light)
   x.paste(h.resize((864,486),Image.Resampling.LANCZOS),(0,y+64))
  if not zoom:
   d=np.abs(origs[1]-origs[0]).max(axis=2);got.append((i,(d>3).sum(),d.max()))
  txt(32,1372,'Mary  /  Real-time WebGL model',29,light,True)
  txt(32,1424,'Same idle motion, gaze, camera and light.',29,muted)
  txt(32,1473,'Only one sample of this blink changed.',29,muted)
  repeat=[1,2,1,4,2][(i+1)%5]*(3 if zoom else 2)
  if zoom and i==1278:repeat+=54;x.save('contact.png')
  proc.stdin.write(x.tobytes()*repeat)
print(got)
proc.stdin.close()
assert proc.wait()==0
