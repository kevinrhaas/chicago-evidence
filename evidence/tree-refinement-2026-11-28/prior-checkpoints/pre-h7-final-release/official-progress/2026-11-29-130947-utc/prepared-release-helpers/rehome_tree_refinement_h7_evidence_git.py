"""Preserve the evidence object store on the larger temporary volume.

Only the evidence repository's already-pushed Git metadata moves. The working
evidence files, all application checkouts, refs and original proof bytes stay
in place. A standard gitdir file keeps the existing evidence checkout usable.
"""
import datetime,hashlib,json,os,shutil,subprocess
from pathlib import Path
W=Path('/workspace/work');repo=W/'chicago-evidence'
source=repo/'.git';saved=Path('/tmp/tree-refinement-evidence-git')
assert source.is_dir() and not source.is_symlink() and not saved.exists()
env=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(name,None)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,env=env,text=True).strip()
assert not git('status','--porcelain')
head=git('rev-parse','HEAD');tree=git('rev-parse','HEAD^{tree}')
assert git('ls-remote','origin','refs/heads/main').split()[0]==head
assert not list(source.rglob('*.lock'))
def index(folder):
 rows={}
 for file in sorted(folder.rglob('*')):
  name=str(file.relative_to(folder))
  if file.is_symlink():rows[name]={'link':os.readlink(file)}
  elif file.is_file():
   with file.open('rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
   rows[name]={'bytes':file.stat().st_size,'sha256':sha}
 return rows
before=index(source);size=sum(x.get('bytes',0) for x in before.values())
assert shutil.disk_usage(saved.parent).free>size+1_000_000_000
shutil.copytree(source,saved,symlinks=True)
assert index(source)==index(saved)==before
staged=W/'tree-refinement-evidence-original-git-metadata';assert not staged.exists()
source.rename(staged)
try:
 source.write_text('gitdir: '+str(saved)+'\n')
 assert Path(git('rev-parse','--show-toplevel')).resolve()==repo.resolve()
 assert Path(git('rev-parse','--absolute-git-dir')).resolve()==saved.resolve()
 assert git('rev-parse','HEAD')==head and git('rev-parse','HEAD^{tree}')==tree
 assert not git('status','--porcelain')
except BaseException:
 source.unlink();staged.rename(source);raise
assert index(staged)==before
shutil.rmtree(staged)
assert git('rev-parse','HEAD')==head and not git('status','--porcelain')
q={'complete':True,'evidence_head':head,'evidence_tree':tree,'original_git_directory':str(source),
   'retained_git_directory':str(saved),'verified_files':len(before),'bytes':size,
   'all_original_git_bytes_preserved_before_switch':True,'application_source_and_refs_untouched':True,
   'standard_gitdir_pointer_verified':True,'workspace_free_bytes':shutil.disk_usage(W).free,
   'tmp_free_bytes':shutil.disk_usage(saved.parent).free,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-evidence-git-rehome.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps(q),flush=True)
