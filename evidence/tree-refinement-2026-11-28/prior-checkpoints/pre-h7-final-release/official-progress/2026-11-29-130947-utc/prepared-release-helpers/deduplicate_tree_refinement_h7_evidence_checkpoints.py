"""Share byte-identical files only inside immutable timestamped checkpoints."""
import datetime,hashlib,json,os,shutil,stat,subprocess
from pathlib import Path
W=Path('/workspace/work');repo=W/'chicago-evidence';base=repo/'evidence/tree-refinement-2026-11-28'
receipt=W/'tree-refinement-h7-evidence-checkpoint-deduplication.json';assert not receipt.exists()
env=dict(os.environ)
for key in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(key,None)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,env=env,text=True).strip()
def digest(file):
 with file.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
assert not git('status','--porcelain');head=git('rev-parse','HEAD');tree=git('write-tree')
manifest=json.loads((base/'manifest.json').read_text());old=manifest['files'];modes={}
for rel,row in old.items():
 file=base/rel;assert digest(file)==row['sha256'] and file.stat().st_size==row['bytes'],rel
 modes[rel]=stat.S_IMODE(file.stat().st_mode)
free=shutil.disk_usage(W).free;catalog={};changed=[]
for file in sorted((base/'official-progress').rglob('*')):
 if not file.is_file() or file.is_symlink():continue
 rel=file.relative_to(base).as_posix();assert rel in old and len(file.relative_to(base/'official-progress').parts)>1
 row=old[rel];key=(row['sha256'],row['bytes'],modes[rel])
 if key not in catalog:catalog[key]=file;continue
 primary=catalog[key]
 if os.path.samefile(primary,file):continue
 assert digest(primary)==row['sha256']
 temp=file.with_name(file.name+'.verified-frozen-share');assert not temp.exists()
 os.link(primary,temp);os.replace(temp,file)
 assert digest(file)==row['sha256'] and stat.S_IMODE(file.stat().st_mode)==modes[rel]
 changed.append({'path':rel,'same_bytes_as':primary.relative_to(base).as_posix(),'sha256':row['sha256'],'bytes':row['bytes']})
for rel,row in old.items():
 file=base/rel;assert digest(file)==row['sha256'] and file.stat().st_size==row['bytes'] and stat.S_IMODE(file.stat().st_mode)==modes[rel],rel
assert not git('status','--porcelain') and git('rev-parse','HEAD')==head and git('write-tree')==tree
q={'complete':True,'only_immutable_timestamped_checkpoints':True,'all_original_file_bytes_modes_and_paths_preserved':True,
   'directories_and_symlinks_unchanged':True,'current_readme_manifest_source_and_git_refs_unchanged':True,
   'frozen_shared_files_must_never_be_edited':True,'files_shared':len(changed),'changed':changed,
   'free_before':free,'free_after':shutil.disk_usage(W).free,'evidence_head_unchanged':head,
   'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
receipt.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k!='changed'}),flush=True)
