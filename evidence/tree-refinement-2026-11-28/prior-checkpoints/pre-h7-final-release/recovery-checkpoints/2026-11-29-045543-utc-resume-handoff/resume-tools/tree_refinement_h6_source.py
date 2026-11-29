"""Actual automated current-Dev head; the manually gated H5 source stays immutable."""
import hashlib,json,subprocess
from pathlib import Path
W=Path('/workspace/work');R=W/'tree-refinement-composition-native-b';A=R/'chicago/4d'
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def load():
 p=json.loads((W/'tree-refinement-h6-source.json').read_text())
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==p['head']
 subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',p['tree']],cwd=R,check=True)
 assert not subprocess.check_output(['git','--no-optional-locks','status','--porcelain'],cwd=R).strip()
 for path,h in p['source_sha256'].items():assert digest(R/path)==h,path
 for path in p['source_absent']:assert not (R/path).exists(),path
 assert p['phase']=='github-current-dev-integration' and p['feature_changes_preserved']
 for name,h in p['previous_proofs_sha256'].items():assert digest(W/name)==h,name
 from tree_refinement_h5_source import load as manual_load
 previous=manual_load();assert previous['head']==p['previous_manual_head'] and previous['tree']==p['previous_manual_tree']
 return p
