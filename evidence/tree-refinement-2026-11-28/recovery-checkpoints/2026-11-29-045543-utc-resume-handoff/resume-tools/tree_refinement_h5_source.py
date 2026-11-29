"""Immutable source for the manually Native-qualified current-Dev integration."""
import hashlib,json,subprocess
from pathlib import Path
W=Path('/workspace/work');R=W/'tree-refinement-composition-native-a';A=R/'chicago/4d'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load():
 p=json.loads((W/'tree-refinement-h5-source.json').read_text())
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==p['head']
 subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',p['tree']],cwd=R,check=True)
 assert not subprocess.check_output(['git','--no-optional-locks','status','--porcelain'],cwd=R).strip()
 for path,h in p['source_sha256'].items():assert digest(R/path)==h,path
 for path in p['source_absent']:assert not (R/path).exists(),path
 assert p['phase']=='manual-current-dev-integration' and p['feature_changes_preserved']
 for name,h in p['previous_proofs_sha256'].items():assert digest(W/name)==h,name
 native=json.loads((W/'tree-refinement-h5-working-native-qualification.json').read_text())
 assert native['complete'] and native['candidate_tree']==p['tree'] and native['native_before_manual_integration_commit']
 return p
