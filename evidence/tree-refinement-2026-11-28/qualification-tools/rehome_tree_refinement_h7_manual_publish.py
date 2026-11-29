"""Preserve the finished manual source's ignored publication, then free its copy."""
import datetime,hashlib,json,shutil,subprocess
from pathlib import Path
from tree_refinement_h7_manual_source import load,W,R
p=load();diag=json.loads((W/'tree-refinement-h7-reload-hold-diagnostic-retry1.json').read_text())
assert diag['complete'] and diag['passed'] and not diag['source_modified']
source=R/'site/4d';saved=Path('/tmp/tree-refinement-h7-precommit-manual-published')
assert source.is_dir() and not source.is_symlink() and not saved.exists()
assert not subprocess.check_output(['git','ls-files','-z','--','site/4d'],cwd=R).strip()
def index(folder):
 rows={}
 for file in sorted(folder.rglob('*')):
  rel=str(file.relative_to(folder))
  if file.is_symlink():rows[rel]={'link':str(file.readlink())}
  elif file.is_file():
   with file.open('rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
   rows[rel]={'bytes':file.stat().st_size,'sha256':sha}
 return rows
before=index(source);size=sum(row.get('bytes',0) for row in before.values())
assert shutil.disk_usage(saved.parent).free>size+200_000_000
shutil.copytree(source,saved,symlinks=True);assert index(saved)==before
shutil.rmtree(source);assert index(saved)==before;load()
record={'complete':True,'source_head':p['head'],'source_tree':p['tree'],'ignored_output_original':str(source),
        'retained_exact_copy':str(saved),'verified_files':len(before),'bytes':size,'all_bytes_preserved':True,
        'native_source_and_refs_unchanged':True,'workspace_free_bytes':shutil.disk_usage(W).free,
        'tmp_free_bytes':shutil.disk_usage(saved.parent).free,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-manual-publisher-rehome.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record),flush=True)
