"""Static actual-source/GLB camera suggestions; no application/browser execution."""
import hashlib,json,math,os,struct,subprocess,datetime
from pathlib import Path
import numpy as np
W=Path('/workspace/work');R=W/'living-flora';A=R/'chicago/4d'
REF='79c238dca750617a1d262f6354346f6c4f2f165d'
ENV={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_OPTIONAL_LOCKS':'0','GIT_TERMINAL_PROMPT':'0'}
inputs={}
def source(path):
    raw=subprocess.check_output(['git','--no-optional-locks','show',REF+':chicago/4d/'+path],cwd=R,env=ENV)
    inputs['chicago/4d/'+path]=hashlib.sha256(raw).hexdigest()
    return raw
def record(path):return json.loads(source(path))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
front=record('data/front_yards/1904.json');lot=next(x for x in front['lots'] if x['parcel']=='prairie_1729')
photo=record('data/reference_views/pullman_house_1729_prairie/taylor_16554_from_south.json')
masters=record('assets/manifest.web.json')['masters']
street=record('data/street_grid/1904.json')
source('renderers/web/js/front-yards.js')
models=[]
for sid in ['pullman_house_1729_prairie','pullman_house_1729_prairie_conservatory','pullman_house_1729_prairie_ranges']:
    side=record('data/sidecars/1904/'+sid+'.json');path=A/'assets'/side['asset']
    assert sha(path)==masters[path.name],sid
    raw=path.read_bytes();jlen=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+jlen]);binary=raw[28+jlen:]
    assert len(doc['nodes'])==1 and not any(k in doc['nodes'][0] for k in ('matrix','translation','scale','rotation'))
    def acc(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']];dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];n={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        return np.ndarray((a['count'],n),dtype=dtype,buffer=binary,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',np.dtype(dtype).itemsize*n),np.dtype(dtype).itemsize)).copy()
    p=side['placement'];t=math.radians(-p['rotation_deg']);c,s=math.cos(t),math.sin(t)
    triangles=[];materials=[]
    for prim in doc['meshes'][0]['primitives']:
        mat=doc['materials'][prim['material']]
        if mat.get('alphaMode')=='BLEND':continue
        points=acc(prim['attributes']['POSITION']);indices=acc(prim['indices']).flatten().astype(int)
        world=np.column_stack((p['local_e']+c*points[:,0]+s*points[:,2],p['local_n']+s*points[:,0]-c*points[:,2],points[:,1]))
        faces=world[indices.reshape(-1,3)];triangles.append(faces);materials.extend([mat.get('name',str(prim['material']))]*len(faces))
    models.append({'id':sid,'sidecar':side,'tri':np.concatenate(triangles),'mat':materials,'master':{'path':str(path),'sha256':masters[path.name],'bytes':path.stat().st_size}})

def support(eye):
    out=[]
    for m in models:
        q=m['tri'];a=q[:,0,:2];v=q[:,1,:2]-a;w=q[:,2,:2]-a;r=np.array(eye)-a;det=v[:,0]*w[:,1]-v[:,1]*w[:,0]
        valid=np.abs(det)>1e-10;u=np.zeros(len(det));z=np.zeros(len(det));u[valid]=(r[:,0]*w[:,1]-r[:,1]*w[:,0])[valid]/det[valid];z[valid]=(v[:,0]*r[:,1]-v[:,1]*r[:,0])[valid]/det[valid]
        selected=np.flatnonzero(valid&(u>=-1e-6)&(z>=-1e-6)&(u+z<=1+1e-6))
        hits={}
        for i in selected:
            height=float(q[i,0,2]+u[i]*(q[i,1,2]-q[i,0,2])+z[i]*(q[i,2,2]-q[i,0,2]));key=(round(height,4),m['mat'][i]);hits[key]=True
        out.extend({'structure':m['id'],'height_above_own_placement_anchor_m':h,'material':mat} for h,mat in sorted(hits))
    return out

def ray(eye,target):
    e=np.array(eye,dtype=float);d=np.array(target,dtype=float)-e;length=float(np.linalg.norm(d));d/=length;hits=[]
    for m in models:
        tri=m['tri'];edge1=tri[:,1]-tri[:,0];edge2=tri[:,2]-tri[:,0];p=np.cross(np.broadcast_to(d,edge2.shape),edge2);det=np.einsum('ij,ij->i',edge1,p)
        valid=np.abs(det)>1e-9;inverse=np.zeros(len(det));inverse[valid]=1/det[valid];t=e-tri[:,0];u=np.einsum('ij,ij->i',t,p)*inverse;q=np.cross(t,edge1);v=q@d*inverse;distance=np.einsum('ij,ij->i',edge2,q)*inverse
        # Two-sided opaque geometry is a conservative blocker check. MASK
        # material triangles are potential blockers; no alpha texture is sampled.
        chosen=np.flatnonzero(valid&(u>=0)&(v>=0)&(u+v<=1)&(distance>0.02)&(distance<length-0.02))
        if len(chosen):
            i=min(chosen,key=lambda x:distance[x]);hits.append({'structure':m['id'],'material':m['mat'][i],'distance_m':round(float(distance[i]),5)})
    return min(hits,key=lambda x:x['distance_m']) if hits else None

def footprint(eye,m):
    p=m['sidecar']['placement'];t=math.radians(-p['rotation_deg']);c,s=math.cos(t),math.sin(t);de,dn=eye[0]-p['local_e'],eye[1]-p['local_n'];u=c*de+s*dn;v=-s*de+c*dn
    poly=m['sidecar']['footprint']['polygon'];inside=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>v)!=(b[1]>v) and u<(b[0]-a[0])*(v-a[1])/(b[1]-a[1])+a[0]:inside=not inside
    return {'structure':m['id'],'local_uv':[u,v],'inside_declared_footprint':inside}

quartet=[(i,lot['shrubs'][i]) for i in [4,5,6,7]];standard=[(1,lot['shrubs'][1])]
poses=[('quartet-street',[1475.5,-3197.0],quartet,30),('quartet-house-terrace',[1460.334,-3178.368],quartet,52),('quartet-east-terrace',[1471.75,-3179.406],quartet,52),('quartet-near-terrace',[1461.5,-3172.5],quartet,74),('standard',[1474.9,-3186.0],standard,60),('rejected-standard-east',[1481.4,-3183.2],standard,60)]
proof=[]
for name,eye,rows,fov in poses:
    target=[sum(r[0] for i,r in rows)/len(rows),sum(r[1] for i,r in rows)/len(rows)]
    mid=sum((r[6] if len(r)>6 else 0)+(r[7] if len(r)>7 else 0)+r[3]*.5 for i,r in rows)/len(rows)
    intersections=support(eye)
    support_y=max([x['height_above_own_placement_anchor_m'] for x in intersections if x['height_above_own_placement_anchor_m']<2.5]+[0.0])
    tests=[]
    for i,row in rows:
        root=(row[6] if len(row)>6 else 0)+(row[7] if len(row)>7 else 0)
        tests.append({'target_id':f'front-yard.prairie_1729.shrub.{i}','range_m':math.hypot(row[0]-eye[0],row[1]-eye[1]),'at_base':ray([*eye,1.7+support_y],[row[0],row[1],root]),'at_midheight':ray([*eye,1.7+support_y],[row[0],row[1],root+row[3]*.5]),'at_top':ray([*eye,1.7+support_y],[row[0],row[1],root+row[3]])})
    proof.append({'id':name,'eye_EN':eye,'eye_above_surface_m':1.7,'target_EN':target,'target_above_surface_m':mid,'target_height_basis':'actual-runtime-stem-midheight','target_height_fraction':.5,'fov_deg':fov,'yaw_deg':math.degrees(math.atan2(target[0]-eye[0],target[1]-eye[1])),'static_support_height_common_zero_anchor_m':support_y,'source_footprints':[footprint(eye,m) for m in models],'actual_master_vertical_intersections':intersections,'opaque_segment_checks_common_zero_anchor':tests})
result={'schema':'living-flora-reported-shrub-camera-static-geometry/v1','source_head':REF,'source_tree':subprocess.check_output(['git','--no-optional-locks','rev-parse',REF+'^{tree}'],cwd=R,env=ENV,text=True).strip(),'source_inputs':[{'path':p,'sha256':h} for p,h in inputs.items()],'actual_asset_inputs':[m['master'] for m in models],'poses':proof,'limits':'Geometry uses three actual master GLBs with sidecar horizontal placements and a COMMON ZERO vertical anchor. Actual terrain-derived differences between building anchors, procedural plants, railings outside these assets, alpha-texture holes and all other scene objects are not resolved here. Triangle blockers are conservative two-sided opaque/MASK intersections; BLEND glass is excluded. Eye height and aim must use actual runtime walking support and actual runtime stem roots. This is camera preparation, not whole-scene visibility or a visual pass.','browser_or_renderer_run':False,'qualification_claimed':False,'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
out=W/'living-flora-reported-shrub-camera-geometry.json';out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'proof':str(out),'sha256':sha(out),'poses':proof},indent=2))
