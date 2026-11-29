"""Preserve the completed reader's full generated tree before freeing its copy."""
import datetime,hashlib,json,os,shutil,stat,subprocess
from pathlib import Path
from tree_refinement_h9_manual_source import load,W,R

p=load();source=R/'site/4d';prior=Path('/tmp/tree-refinement-h8-precommit-manual-published')
saved=Path('/tmp/tree-refinement-h9-precommit-manual-published');receipt=W/'tree-refinement-h9-manual-publisher-rehome.json'
assert source.is_dir() and not source.is_symlink() and not saved.exists() and not receipt.exists()
assert not subprocess.check_output(['git','ls-files','-z','--','site/4d'],cwd=R).strip()
def index(root):
 rows={}
 for file in [root,*sorted(root.rglob('*'))]:
  name=file.relative_to(root).as_posix();mode=stat.S_IMODE(file.lstat().st_mode)
  if file.is_symlink():rows[name]={'link':str(file.readlink()),'mode':mode}
  elif file.is_dir():rows[name]={'directory':True,'mode':mode}
  elif file.is_file():
   with file.open('rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
   rows[name]={'bytes':file.stat().st_size,'sha256':sha,'mode':mode}
  else:raise AssertionError('Unexpected publisher entry: '+str(file))
 return rows
before=index(source);old=index(prior);copied=shared=0
saved.mkdir()
for name,row in before.items():
 src=source/name;dst=saved/name
 if row.get('directory'):dst.mkdir(parents=True,exist_ok=True);dst.chmod(row['mode'])
 elif 'link' in row:dst.parent.mkdir(parents=True,exist_ok=True);dst.symlink_to(row['link'])
 elif old.get(name)==row:os.link(prior/name,dst);shared+=row['bytes']
 else:shutil.copy2(src,dst);copied+=row['bytes']
assert index(saved)==before,'Do not remove any original before its complete archive is verified'
shutil.rmtree(source);assert index(saved)==before;load()
q={'complete':True,'head':p['head'],'tree':p['tree'],'ignored_output_original':str(source),
   'retained_exact_copy':str(saved),'all_file_directory_symlink_paths_bytes_and_modes_preserved':True,
   'verified_entries':len(before),'directories_including_empty':sum(bool(row.get('directory')) for row in before.values()),
   'file_bytes':sum(row.get('bytes',0) for row in before.values()),'copied_distinct_bytes':copied,
   'identical_frozen_bytes_shared':shared,'native_and_manual_source_and_refs_unchanged':True,
   'payload_index_sha256':hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),
   'workspace_free_bytes':shutil.disk_usage(W).free,'tmp_free_bytes':shutil.disk_usage('/tmp').free,
   'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
receipt.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
