"""Offline review indices/contact sheets; originals remain unchanged."""
from pathlib import Path
import sys,json,hashlib,datetime
from PIL import Image,ImageOps,ImageDraw,ImageFont
root=Path(sys.argv[1])
p=json.loads((root/'proof.json').read_text())
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
for profile in ['desktop','phone']:
    frames=[c for c in p['captures'] if c['profile']==profile]+[{**c,'label':Path(c['file']).stem} for t in p.get('townProofs',[]) if t['profile']==profile for c in t['captures']]
    if not frames: continue
    w,h=(640,430) if profile=='desktop' else (300,635)
    cols=2 if profile=='desktop' else 3
    rows=(len(frames)+cols-1)//cols
    sheet=Image.new('RGB',(cols*w,rows*h+40),(22,23,25))
    draw=ImageDraw.Draw(sheet)
    draw.text((12,10),'Actual app face import · diagnostic world clocks held',font=font,fill='white')
    for i,c in enumerate(frames):
        x,y=(i%cols)*w,(i//cols)*h+40
        im=Image.open(root/c['file']).convert('RGB')
        im.thumbnail((w,h-30))
        sheet.paste(im,(x+(w-im.width)//2,y))
        draw.text((x+8,y+h-25),c['label'],font=font,fill='white')
    sheet.save(root/(profile+'-contact.jpg'),quality=90)
# This index records a fresh proof run. It never claims the absent older bundle's identity.
rows=[]
for f in sorted(root.rglob('*')):
    if f.is_file() and f.name not in ['artifact-manifest.json','summary.json']:
        raw=f.read_bytes(); rows.append({'path':str(f.relative_to(root)),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
summary={'candidateTree':p['candidateTree'],'sourceHead':p['sourceHead'],'capturedAt':p['startedAt'],'finishedAt':p.get('finishedAt'),
 'actualPngCount':len(list(root.glob('*.png'))),'profileCounts':{x:sum(c['profile']==x for c in p['captures'])+sum(len(t['captures']) for t in p.get('townProofs',[]) if t['profile']==x) for x in ['desktop','phone']},
 'checks':p['checks'],'failures':p['failures'],'errors':p['errors'],'packageIds':{x['label']:x['id'] for x in p['packageMetadata']},
 'limitations':p['limits'],'contentBytes':sum(r['bytes'] for r in rows),'contentFileCount':len(rows)}
(root/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
raw=(root/'summary.json').read_bytes(); rows.append({'path':'summary.json','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
(root/'artifact-manifest.json').write_text(json.dumps({'candidateTree':p['candidateTree'],'createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':rows},indent=2)+'\n')
print(json.dumps(summary,indent=2))
