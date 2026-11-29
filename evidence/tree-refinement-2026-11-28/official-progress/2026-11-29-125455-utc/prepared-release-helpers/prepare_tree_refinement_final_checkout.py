"""Materialize committed final heads without changing the Native-qualified manual source.

Code and every tracked publisher destination are private. Fixed input data may
share the frozen manual source's inodes. Git blob updates unlink changed paths
first; never reset an uncached whole tree or chmod a shared inode. Do not run a
local source regenerator here without first privatizing its mutable outputs.
"""
import datetime,json,os,shutil,subprocess,sys
from pathlib import Path
from tree_refinement_h9_manual_source import load,W,R as source

p=load();target=W/'tree-refinement-latest-release'
env=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(name,None)
def git(root,*args):return subprocess.check_output(['git',*args],cwd=root,env=env)
def entries(root,ref):
 rows={}
 for raw in git(root,'ls-tree','-r','-z',ref).split(b'\0'):
  if not raw:continue
  meta,name=raw.split(b'\t',1);mode,kind,oid=meta.decode().split();assert kind=='blob'
  name=os.fsdecode(name);assert not Path(name).is_absolute() and '..' not in Path(name).parts
  rows[name]=(mode,oid)
 return rows
code={'.js','.mjs','.cjs','.py','.sh','.html','.css','.ts','.tsx','.jsx','.md'}
if sys.argv[1:]==['prepare']:
 assert not target.exists()
 wanted=entries(source,p['head'])
 def private(name):return name.startswith(('site/','.github/','chicago/4d/tools/')) or Path(name).suffix in code or name in ('.gitignore','.gitattributes')
 needed=sum((source/name).stat().st_size for name,(mode,oid) in wanted.items() if mode!='120000' and private(name))
 assert shutil.disk_usage(W).free>needed+800_000_000,(needed,shutil.disk_usage(W).free)
 subprocess.run(['git','clone','--quiet','--shared','--no-checkout',str(source),str(target)],env=env,check=True)
 subprocess.run(['git','remote','set-url','origin',git(source,'remote','get-url','origin').decode().strip()],cwd=target,env=env,check=True)
 subprocess.run(['git','read-tree',p['head']],cwd=target,env=env,check=True)
 subprocess.run(['git','update-ref','refs/remotes/origin/dev',p['base']],cwd=target,env=env,check=True)
 shared=copied=0
 for name,(mode,oid) in wanted.items():
  src=source/name;dst=target/name;dst.parent.mkdir(parents=True,exist_ok=True)
  if mode=='120000':dst.symlink_to(os.readlink(src))
  elif private(name):shutil.copy2(src,dst);copied+=src.stat().st_size
  else:os.link(src,dst);shared+=src.stat().st_size
 package=json.loads((source/'chicago/4d/docs/RESEARCH/glessner-v4-recovery/manifest.json').read_text())
 for rel,row in package['files'].items():
  src=source/'chicago/4d'/rel;dst=target/'chicago/4d'/rel
  if not dst.exists():
   assert src.is_file() and src.stat().st_size==row['bytes']
   dst.parent.mkdir(parents=True,exist_ok=True);os.link(src,dst)
 for root in (target,source,W/'tree-refinement-official-current',W/'tree-refinement-reload-native-a',W/'tree-refinement-latest-native-only',W/'better-trees-refinement',W/'tree-refinement-composition-native-a',W/'tree-refinement-composition-native-b'):
  subprocess.run(['git','update-index','--refresh'],cwd=root,env=env,stdout=subprocess.DEVNULL,check=True)
 details={'shared_fixed_input_bytes':shared,'private_code_and_tracked_publisher_destination_bytes':copied,'tracked_files':len(wanted)}
elif len(sys.argv)==3 and sys.argv[1]=='update':
 head=sys.argv[2];assert len(head)==40 and all(c in '0123456789abcdef' for c in head)
 assert target.is_dir() and not target.is_symlink()
 before=git(target,'rev-parse','HEAD').decode().strip()
 assert not git(target,'--no-optional-locks','status','--porcelain').strip()
 subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',head],cwd=target,env=env,check=True)
 original=entries(target,before);wanted=entries(target,head)
 changed=[name for name,row in wanted.items() if original.get(name)!=row]
 for name in set(original)-set(wanted):
  dest=target/name
  if dest.is_file() or dest.is_symlink():dest.unlink()
 reader=subprocess.Popen(['git','cat-file','--batch'],cwd=target,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 try:
  for name in changed:
   mode,oid=wanted[name];dest=target/name
   if dest.is_file() or dest.is_symlink():dest.unlink()
   dest.parent.mkdir(parents=True,exist_ok=True)
   reader.stdin.write((oid+'\n').encode());reader.stdin.flush()
   header=reader.stdout.readline().decode().split();assert header[:2]==[oid,'blob']
   size=int(header[2]);data=reader.stdout.read(size);assert len(data)==size and reader.stdout.read(1)==b'\n'
   if mode=='120000':dest.symlink_to(os.fsdecode(data))
   else:
    assert mode in ('100644','100755');dest.write_bytes(data);dest.chmod(0o755 if mode=='100755' else 0o644)
 finally:reader.stdin.close();reader.wait()
 subprocess.run(['git','read-tree','-i','-m',before,head],cwd=target,env=env,check=True)
 subprocess.run(['git','update-ref','HEAD',head],cwd=target,env=env,check=True)
 subprocess.run(['git','update-index','--refresh'],cwd=target,env=env,stdout=subprocess.DEVNULL,check=True)
 details={'previous_head':before,'updated_paths':changed,'all_changed_paths_private_before_writing':True}
else:raise SystemExit('Use prepare, or update <actual observed canonical head>.')
subprocess.run(['bash','chicago/4d/tools/setup-merge-drivers.sh'],cwd=target,env=env,stdout=subprocess.DEVNULL,check=True)
assert not git(target,'--no-optional-locks','status','--porcelain').strip()
load()
q={'complete':True,'root':str(target),'head':git(target,'rev-parse','HEAD').decode().strip(),
   'tree':git(target,'write-tree').decode().strip(),'immutable_manual_source_and_prior_refs_preserved':True,
   'no_application_commit_created':True,'details':details,'workspace_free_bytes':shutil.disk_usage(W).free,
   'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-final-checkout-materialization.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps({k:v for k,v in q.items() if k!='details'}),flush=True)
