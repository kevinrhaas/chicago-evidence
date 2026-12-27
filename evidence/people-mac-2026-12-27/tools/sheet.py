import sys
from PIL import Image,ImageDraw
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=sys.argv[4:]
ims=[]
for p in L:
    p,*c=p.split('@'); im=Image.open(p).convert('RGB')
    if c:
        a=[float(x) for x in c[0].split(',')]; W,H=im.size; im=im.crop((int(a[0]*W),int(a[1]*H),int(a[2]*W),int(a[3]*H)))
    im=im.resize((w,round(im.height*w/im.width)),3); ImageDraw.Draw(im).text((6,4),p.split('/')[-1].rsplit('.',1)[0]+(' SW' if '/sw/' in p else ''),fill=(255,0,0)); ims.append(im)
h=max(i.height for i in ims); S=Image.new('RGB',(cols*w,h*((len(ims)+cols-1)//cols)))
for i,im in enumerate(ims): S.paste(im,((i%cols)*w,(i//cols)*h))
S.save(out,quality=88)
