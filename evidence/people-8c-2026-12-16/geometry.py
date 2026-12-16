"""From chicago/4d run python3 geometry.py OUTPUT_DIR. Static GLB resource inventory, no material merging assumed."""
import csv,hashlib,json,struct,sys
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir(exist_ok=True)
rows=[];details=[]
for p in sorted(Path('assets/humans/web').glob('*.lod[0-3].glb')):
 if 'fixture' in p.name:continue
 asset,rest=p.name.split('.lod');lod=int(rest[0]);b=p.read_bytes()
 magic,version,size,n,t=struct.unpack_from('<4s4I',b)
 assert magic==b'glTF' and version==2 and size==len(b) and t==0x4E4F534A
 g=json.loads(b[20:20+n]);a=g['accessors']; materials=set(); v=tr=skin=parts=0
 for i,m in enumerate(g['meshes']):
  for j,r in enumerate(m['primitives']):
   mode=r.get('mode',4);assert mode==4,mode
   count=a[r['attributes']['POSITION']]['count']
   idx=a[r['indices']]['count'] if 'indices' in r else count
   assert idx%3==0
   name=g['materials'][r['material']]['name'];materials.add(r['material'])
   v+=count;tr+=idx//3;skin+=count if 'JOINTS_0' in r['attributes'] else 0;parts+=1
   details.append(dict(asset=asset,lod=lod,mesh=m.get('name',i),primitive=j,material=name,vertices=count,triangles=idx//3))
 rows.append(dict(asset=asset,lod=lod,triangles=tr,vertices=v,skinned_vertices=skin,primitives=parts,materials=len(materials),glb_bytes=size,sha256=hashlib.sha256(b).hexdigest()))
assert len(rows)==140 and len({r['asset'] for r in rows})==35
for filename,records in [('geometry',rows),('primitives',details)]:
 with (out/(filename+'.csv')).open('w') as f:
  writer=csv.DictWriter(f,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
for m in ['triangles','vertices','skinned_vertices','primitives','materials','glb_bytes']:
 print(m, [sum(r[m] for r in rows if r['lod']==i) for i in range(4)])
for a,b in zip(rows,rows[1:]):
 if b['lod']==0:continue
 assert a['asset']==b['asset'] and a['lod']==b['lod']-1
 if b['triangles']>=a['triangles']:
  print(b['asset'],b['lod'],[(a[k],b[k]) for k in ('triangles','skinned_vertices','primitives','materials','glb_bytes')])
