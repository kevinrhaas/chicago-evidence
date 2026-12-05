"""Preserve all texture coordinates and select a documented region of the pinned Wine Store source."""
import collections,hashlib,json,sys,zipfile
from pathlib import Path
import numpy as np
from scipy.sparse import coo_array
from scipy.sparse.csgraph import connected_components
root=Path(__file__).parent
archive=root/'wine-matterpak.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='faa9f97fdcf33cac60fe050a7cce5eb00d127598923b065501a791f497e54929'
with zipfile.ZipFile(archive) as z:
 name=next(n for n in z.namelist() if n.endswith('.obj'))
 pos=[];uv=[];face=[];coords=[];mats=[];material=''
 for line in z.read(name).splitlines():
  args=line.split()
  if not args:continue
  k=args[0]
  if k==b'v':pos.append(line)
  elif k==b'vt':uv.append(line)
  elif k==b'usemtl':material=args[1].decode()
  elif k==b'f':
   corners=[i.split(b'/') for i in args[1:]]
   face.append([int(i[0])-1 for i in corners]);coords.append([int(i[1])-1 for i in corners]);mats.append(material)
 pts=np.array([[float(x) for x in l.split()[1:4]] for l in pos])
 ix=np.array(face); tex=np.array(coords);mats=np.array(mats)
 _,inv=np.unique(pts.round(6),axis=0,return_inverse=True);tri=inv[ix]
 graph=coo_array((np.ones(tri.size,np.int8),(tri.flatten(),tri[:,[1,2,0]].flatten())),shape=(inv.max()+1,)*2)
 n,labels=connected_components(graph,directed=False)
 ids=labels[tri[:,0]]; numbers=np.bincount(ids); ordered=np.argsort(-numbers)
 master=ordered[0]; print('Global scan',len(ix),'triangles,',n,'components; largest',numbers[master],flush=True)
 # Only review a component demonstrably detached in the complete scan. Keep a nearby
 # source excerpt for shell context without treating the crop boundary as object evidence.
 for i in ordered[1:]:
  if not 8<=numbers[i]<=360:continue
  group=np.where(ids==i)[0];xyz=pts[ix[group]].reshape(-1,3);lo=xyz.min(axis=0);hi=xyz.max(axis=0)
  if max(hi-lo)>1.6 or hi[2]-lo[2]<.06 or len(set(mats[group]))>2:continue
  center=(lo+hi)/2
  neighbors=np.max(abs(pts[ix].mean(axis=1)[:,:2]-center[:2]),axis=1)<1.2
  c=collections.Counter(mats[neighbors & (ids==master)])
  if not c:continue
  use=[m for m,_ in c.most_common(1)]
  region=np.where(neighbors & (ids==master) & np.isin(mats,use))[0]
  if not 25<=len(region)<=15000:continue
  bb=pts[ix[region]].reshape(-1,3)
  if lo[2]-bb[:,2].min()<.08 or bb[:,2].max()-hi[2]<.08:continue
  break
 else:raise ValueError('No representative component with bounded room context')
 chosen=np.r_[region,group]; usedv=np.unique(ix[chosen]);useduv=np.unique(tex[chosen])
 vi={int(v):j+1 for j,v in enumerate(usedv)};ti={int(v):j+1 for j,v in enumerate(useduv)}
 out=[b'mtllib source.mtl',*(pos[j] for j in usedv),*(uv[j] for j in useduv)]
 mtl=[]; textures={}
 for a in sorted(set(mats[chosen])):
  basename=Path(a).name
  texname=next(n for n in z.namelist() if n==str(Path(name).parent/basename))
  textures[basename]=z.read(texname)
  mtl.extend([f'newmtl {basename}',f'map_Kd {basename}',''])
 for label,seq in [('context',region),('complete-source-component',group)]:
  out.append(f'o {label}'.encode());active=None
  for j in seq:
   if active!=mats[j]:active=mats[j];out.append(f'usemtl {active}'.encode())
   out.append(('f '+' '.join(f'{vi[v]}/{ti[t]}' for v,t in zip(ix[j],tex[j]))).encode())
 with zipfile.ZipFile(root/'source.zip','w',zipfile.ZIP_DEFLATED) as subset:
  subset.writestr('source.obj',b'\n'.join(out)+b'\n');subset.writestr('source.mtl','\n'.join(mtl))
  for k,data in textures.items():subset.writestr(k,data)
 print('Representative context',len(region),'whole detached component',len(group),'texture files',len(textures),flush=True)
 (root/'evidence.json').write_text(json.dumps(dict(componentFaces=group.tolist(),contextFaces=region.tolist(),componentBounds=[lo.tolist(),hi.tolist()],textureDigests={k:hashlib.sha256(v).hexdigest() for k,v in textures.items()})))
 (root/'metadata.json').write_text(json.dumps(dict(title='Wine Store source excerpt',credit='Matterport',license='Chicago 4D project owner confirmed public sharing of this Matterport sample on 2026-12-02.',archiveSha256=hashlib.sha256((root/'source.zip').read_bytes()).hexdigest())))
