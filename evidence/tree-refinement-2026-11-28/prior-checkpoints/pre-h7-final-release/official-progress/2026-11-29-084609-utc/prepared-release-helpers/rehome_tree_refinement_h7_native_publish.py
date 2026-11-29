"""Move only the completed Native reader's ignored mirror, preserving every byte."""
import datetime,hashlib,json,shutil,subprocess
from pathlib import Path
from tree_refinement_h7_manual_source import load,W
p=load();q=json.loads((W/'tree-refinement-h7-working-native-qualification.json').read_text())
assert q['complete'] and q['candidate_tree']==p['tree']
root=W/'tree-refinement-latest-native-only';source=root/'site/4d';saved=Path('/tmp/tree-refinement-h7-precommit-native-published')
assert source.is_dir() and not source.is_symlink() and not saved.exists()
assert not subprocess.check_output(['git','ls-files','-z','--','site/4d'],cwd=root).strip()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()==q['head_before_manual_commit']
subprocess.run(['git','diff','--cached','--quiet',p['tree']],cwd=root,check=True)
def index(folder):
 result={}
 for file in sorted(folder.rglob('*')):
  name=str(file.relative_to(folder))
  if file.is_symlink():result[name]={'link':str(file.readlink())}
  elif file.is_file():
   with file.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
   result[name]={'bytes':file.stat().st_size,'sha256':sha}
 return result
before=index(source);size=sum(v.get('bytes',0) for v in before.values())
assert shutil.disk_usage(saved.parent).free>size+200_000_000
shutil.copytree(source,saved,symlinks=True);assert index(saved)==before
shutil.rmtree(source)
assert index(saved)==before;load()
record={'complete':True,'ignored_output_original':str(source),'retained_exact_copy':str(saved),'verified_files':len(before),'bytes':size,
        'all_bytes_preserved':True,'native_source_and_refs_unchanged':True,'workspace_free_bytes':shutil.disk_usage(W).free,
        'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-native-publisher-rehome.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record),flush=True)
