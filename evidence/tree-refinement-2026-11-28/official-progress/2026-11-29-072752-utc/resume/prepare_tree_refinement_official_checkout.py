"""Prepare a private checkout for the canonical lap's future committed head."""
import datetime,json,os,shutil,subprocess
from pathlib import Path
from tree_refinement_h6_source import load,W,R
p=load();target=W/'tree-refinement-official-current';assert not target.exists()
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
def git(*a,root=R):return subprocess.check_output(['git',*a],cwd=root,env=env,text=True).strip()
assert shutil.disk_usage(W).free>2_600_000_000,'Review reproducible publisher outputs before allocating a new checkout'
subprocess.run(['git','clone','--quiet','--shared','--no-checkout',str(R),str(target)],env=env,check=True)
subprocess.run(['git','remote','set-url','origin',git('remote','get-url','origin')],cwd=target,env=env,check=True)
subprocess.run(['git','read-tree',p['head']],cwd=target,env=env,check=True)
subprocess.run(['git','update-ref','refs/remotes/origin/dev',p['base']],cwd=target,env=env,check=True)
# Native reads fixed binary inputs. All editable source, compressed containers,
# spreadsheets and every tracked publisher destination stay private. Preserve
# executable bits; never chmod an inode shared with an immutable source.
binary={'.glb','.png','.jpg','.jpeg','.webp','.avif','.gif','.tif','.tiff','.pdf','.zip','.mp4','.webm','.woff','.woff2','.ttf','.otf','.ico','.bin','.wav','.mp3','.ogg'}
shared=private=count=0
for rel in subprocess.check_output(['git','ls-files','-z'],cwd=R).decode().split('\0'):
 if not rel:continue
 source=R/rel;dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True)
 if source.is_symlink():dest.symlink_to(os.readlink(source))
 elif rel.startswith('chicago/4d/') and source.suffix.lower() in binary:
  os.link(source,dest);shared+=source.stat().st_size
 else:shutil.copy2(source,dest);private+=source.stat().st_size
 count+=1
subprocess.run(['bash','chicago/4d/tools/setup-merge-drivers.sh'],cwd=target,env=env,check=True,stdout=subprocess.DEVNULL)
assert git('rev-parse','HEAD',root=target)==p['head']
assert not git('--no-optional-locks','status','--porcelain',root=target)
load()
q={'complete':True,'source_head_before_official_push':p['head'],'source_tree_before_official_push':p['tree'],'workspace':str(target),'shared_fixed_binary_input_bytes':shared,'private_source_and_publisher_destination_bytes':private,'tracked_files':count,'all_existing_sources_unchanged':True,'not_a_new_qualification':True,'next':'Fetch the observed official head into this checkout, reset only this private checkout, verify ownership/provenance/preservation and pin a new source proof before running release checks.','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-official-checkout-preparation.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q))
