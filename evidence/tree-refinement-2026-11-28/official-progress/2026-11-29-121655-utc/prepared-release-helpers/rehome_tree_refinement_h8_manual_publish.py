"""Preserve every generated file, then free only its verified ignored duplicate."""
import datetime,hashlib,json,os,shutil,stat,subprocess
from pathlib import Path
from tree_refinement_h8_manual_source import load,W,R

p=load();source=R/'site/4d';previous=Path('/tmp/tree-refinement-h8-precommit-native-published')
saved=Path('/tmp/tree-refinement-h8-precommit-manual-published')
receipt=W/'tree-refinement-h8-manual-publisher-rehome.json'
assert not receipt.exists() and source.is_dir() and not source.is_symlink()
assert previous.is_dir() and not previous.is_symlink() and not saved.exists()
assert not subprocess.check_output(['git','ls-files','-z','--','site/4d'],cwd=R).strip()
def index(root):
 rows={}
 for file in sorted(root.rglob('*')):
  name=file.relative_to(root).as_posix();mode=stat.S_IMODE(file.lstat().st_mode)
  if file.is_symlink():rows[name]={'link':str(file.readlink()),'mode':mode}
  elif file.is_file():
   with file.open('rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
   rows[name]={'bytes':file.stat().st_size,'sha256':sha,'mode':mode}
 return rows
before=index(source);retained=index(previous);copied=0;shared=0;distinct=[]
saved.mkdir()
for name,row in before.items():
 src=source/name;dst=saved/name;dst.parent.mkdir(parents=True,exist_ok=True)
 if 'link' in row:dst.symlink_to(row['link'])
 elif row==retained.get(name):os.link(previous/name,dst);shared+=row['bytes']
 else:shutil.copy2(src,dst);copied+=row['bytes'];distinct.append(name)
assert index(saved)==before,'Keep the original until its complete frozen copy is verified'
size=sum(row.get('bytes',0) for row in before.values())
shutil.rmtree(source)
assert index(saved)==before
load()
q={'complete':True,'head':p['head'],'tree':p['tree'],'ignored_output_original':str(source),
   'retained_exact_copy':str(saved),'verified_files':len(before),'bytes':size,
   'copied_distinct_bytes':copied,'distinct_paths':distinct,'identical_frozen_bytes_shared':shared,
   'all_paths_bytes_modes_and_symlink_targets_retained':True,
   'native_and_manual_source_and_refs_unchanged':True,
   'payload_index_sha256':hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),
   'workspace_free_bytes':shutil.disk_usage(W).free,
   'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
receipt.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
