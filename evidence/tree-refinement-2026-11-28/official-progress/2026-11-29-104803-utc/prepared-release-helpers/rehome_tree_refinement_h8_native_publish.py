"""Preserve the completed H8 Native reader's ignored mirror and free its copy."""
import datetime,hashlib,json,shutil,subprocess
from pathlib import Path
from tree_refinement_h8_manual_source import load,W
p=load();q=json.loads((W/'tree-refinement-h8-working-native-qualification.json').read_text())
assert q['complete'] and q['candidate_tree']==p['tree']
root=W/'tree-refinement-reload-native-b';source=root/'site/4d';saved=Path('/tmp/tree-refinement-h8-precommit-native-published')
assert source.is_dir() and not source.is_symlink() and not saved.exists()
assert not subprocess.check_output(['git','ls-files','-z','--','site/4d'],cwd=root).strip()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()==q['head_before_manual_commit']
subprocess.run(['git','diff','--cached','--quiet',p['tree']],cwd=root,check=True)
def index(folder):
 rows={}
 for file in sorted(folder.rglob('*')):
  name=str(file.relative_to(folder))
  if file.is_symlink():rows[name]={'link':str(file.readlink())}
  elif file.is_file():
   with file.open('rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
   rows[name]={'bytes':file.stat().st_size,'sha256':sha}
 return rows
before=index(source);size=sum(v.get('bytes',0) for v in before.values())
assert shutil.disk_usage(saved.parent).free>size+200_000_000
shutil.copytree(source,saved,symlinks=True);assert index(saved)==before
shutil.rmtree(source);assert index(saved)==before;load()
record={'complete':True,'source_head':p['head'],'source_tree':p['tree'],'ignored_output_original':str(source),
        'retained_exact_copy':str(saved),'verified_files':len(before),'bytes':size,'all_bytes_preserved':True,
        'native_source_and_refs_unchanged':True,'workspace_free_bytes':shutil.disk_usage(W).free,
        'tmp_free_bytes':shutil.disk_usage(saved.parent).free,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h8-native-publisher-rehome.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record),flush=True)
