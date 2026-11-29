"""Second independent Native reader; never regenerate or author source here.

Native is a read-only source gate and has already preserved complete tracked
inputs in the earlier runs. Fixed data/binary inputs share candidate inodes;
code, Git metadata, tracked publisher destinations, publication and temp outputs
are private. No chmod is applied to a shared inode. Validate all source bytes
before and after every original invocation, and stop on any unexpected writer.
"""
import datetime,hashlib,json,os,shutil,subprocess
from pathlib import Path
from tree_refinement_h6_source import load,W

load()
prep=json.loads((W/'tree-refinement-h7-manual-working-preparation.json').read_text())
preserve=json.loads((W/'tree-refinement-h7-working-preservation.json').read_text())
assert prep['canonical_prepare_complete'] and preserve['complete'] and preserve['candidate_tree']==prep['candidate_tree']
source=Path(prep['workspace']);target=W/'tree-refinement-latest-native-only'
assert not target.exists()
env=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(name,None)
def git(root,*args):return subprocess.check_output(['git',*args],cwd=root,env=env,text=True).strip()
assert git(source,'rev-parse','HEAD')==prep['from_head']
assert git(source,'write-tree')==prep['candidate_tree'] and not git(source,'diff','--name-only')
subprocess.run(['git','clone','--quiet','--shared','--no-checkout',str(source),str(target)],env=env,check=True)
subprocess.run(['git','remote','set-url','origin',git(source,'remote','get-url','origin')],cwd=target,env=env,check=True)
subprocess.run(['git','read-tree',prep['candidate_tree']],cwd=target,env=env,check=True)
subprocess.run(['git','update-ref','refs/remotes/origin/dev',prep['dev']],cwd=target,env=env,check=True)
code={'.js','.mjs','.cjs','.py','.sh','.html','.css','.ts','.tsx','.jsx','.md'}
rows=[];private=shared=0
for row in subprocess.check_output(['git','ls-tree','-r','-z',prep['candidate_tree']],cwd=source,env=env).split(b'\0'):
 if not row:continue
 meta,raw=row.split(b'\t',1);mode,kind,oid=meta.decode().split();assert kind=='blob'
 name=os.fsdecode(raw);src=source/name;dst=target/name
 assert not Path(name).is_absolute() and '..' not in Path(name).parts
 mutable=name.startswith(('site/','.github/','chicago/4d/tools/')) or src.suffix in code or name in ('.gitignore','.gitattributes')
 rows.append((name,src,dst,mode,mutable))
needed=sum(src.stat().st_size for _,src,_,mode,mutable in rows if mutable and mode!='120000')
assert shutil.disk_usage(W).free>needed+800_000_000,(needed,shutil.disk_usage(W).free)
for name,src,dst,mode,mutable in rows:
 dst.parent.mkdir(parents=True,exist_ok=True)
 if mode=='120000':dst.symlink_to(os.readlink(src))
 elif mutable:
  shutil.copy2(src,dst);private+=src.stat().st_size
 else:
  os.link(src,dst);shared+=src.stat().st_size
# The publisher recovers only absent ignored Glessner artifacts and verifies
# existing ones. Preserve those exact read-only native inputs without copying
# another 271 MB; nothing here uses them as a new generation target.
package=json.loads((source/'chicago/4d/docs/RESEARCH/glessner-v4-recovery/manifest.json').read_text())
for rel,row in package['files'].items():
 src=source/'chicago/4d'/rel;dst=target/'chicago/4d'/rel
 if not dst.exists():
  assert src.is_file() and src.stat().st_size==row['bytes']
  dst.parent.mkdir(parents=True,exist_ok=True);os.link(src,dst)
subprocess.run(['bash','chicago/4d/tools/setup-merge-drivers.sh'],cwd=target,env=env,stdout=subprocess.DEVNULL,check=True)
for root in (source,target,W/'better-trees-refinement',W/'tree-refinement-composition-native-a',W/'tree-refinement-composition-native-b'):
 subprocess.run(['git','update-index','--refresh'],cwd=root,env=env,stdout=subprocess.DEVNULL,check=True)
for root in (source,target):
 assert git(root,'rev-parse','HEAD')==prep['from_head']
 subprocess.run(['git','diff','--cached','--quiet',prep['candidate_tree']],cwd=root,env=env,check=True)
 assert not git(root,'diff','--name-only')
load()
q={'complete':True,'head_before_manual_commit':prep['from_head'],'candidate_tree':prep['candidate_tree'],
   'dev':prep['dev'],'workspace':str(target),'shared_read_only_native_input_bytes':shared,
   'private_code_and_tracked_publisher_destination_bytes':private,'tracked_files':len(rows),
   'native_only_no_regeneration_no_source_edits_no_app_commits':True,
   'all_source_and_old_refs_unchanged':True,'workspace_free_bytes':shutil.disk_usage(W).free,
   'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-native-reader-preparation.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps(q),flush=True)
