# Prepared command only. Root runs AFTER the reviewed R8 post scan and before
# manual commit. This preserves the original R8 post receipt and writes a NEW envelope.
python3 - <<'PY'
from pathlib import Path
import datetime, hashlib, json, shutil, stat
W=Path('/workspace/work');M=W/'living-flora';R=Path('/dev/shm/living-flora-native-source-r7')
O=W/'living-flora-native-source-r8-post-observations'
P=W/'living-flora-native-source-r8-post-envelope.json'
assert not O.exists() and not P.exists() and not O.is_symlink() and not P.is_symlink()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ref(p):return {'path':str(p),'sha256':sha(p)}
def copied(source,name):
 target=O/name;target.parent.mkdir(parents=True,exist_ok=True)
 assert source.is_file() and not source.is_symlink() and not target.exists()
 with source.open('rb') as src,target.open('xb') as dst:shutil.copyfileobj(src,dst)
 return ref(target)
qpath=W/'living-flora-native-r8-qualification.json';q=json.loads(qpath.read_text())
assert q['complete'] is True and q['complete_before_manual_commit'] is True
layoutrow=q['source']['execution_layout'];assert sha(layoutrow['path'])==layoutrow['sha256']
layout=json.loads(Path(layoutrow['path']).read_text())
basepath=W/'living-flora-native-source-r8-post.json';base=json.loads(basepath.read_text())
assert base['native_qualification']==ref(qpath) and base['layout']==layoutrow
started=now();assert q['utc']<base['created_utc']<=started
O.mkdir()
manifest=copied(R/'chicago/4d/docs/RESEARCH/glessner-v4-recovery/manifest.json','recovery-manifest.json')
packages={}
for row in layout['runtime_packages']:
 source=Path(row['path']);rel=source.relative_to('/dev/shm/living-flora-native-r7-support/node_modules')
 packages[str(rel)]=copied(source,'runtime/'+str(rel));assert packages[str(rel)]['sha256']==row['sha256']
tickets={}
initial=q['source']['ticket_before_text'];assert sha(initial['path'])==initial['sha256']
tickets['before']=copied(Path(initial['path']),'before-T-3866.md')
matches=list((R/'chicago/4d/tickets/T-3750-3999').glob('T-3866-*.md'));assert len(matches)==1
tickets['after']=copied(matches[0],'after-T-3866.md')
assets={}
for name in layout['recovery_outputs']:
 assets[name]={}
 for label,root in [('manual',M),('execution',R)]:
  source=root/'chicago/4d'/name;s=source.lstat();assert stat.S_ISREG(s.st_mode)
  assets[name][label]={'path':str(source),'sha256':sha(source),'bytes':s.st_size,
   'mode':'100755' if s.st_mode&0o111 else '100644','permissions':stat.S_IMODE(s.st_mode)}
out={'schema':'living-flora-native-execution-post-envelope/v1','complete':True,'underlying_post':ref(basepath),
 'layout':layoutrow,'native_qualification':ref(qpath),'observations_started_utc':started,'created_utc':now(),
 'recovery_manifest':manifest,'runtime_package_copies':packages,'ticket_copies':tickets,'ignored_assets_after':assets}
with P.open('x') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps({'post_envelope':ref(P),'observations_directory':str(O)}))
PY
