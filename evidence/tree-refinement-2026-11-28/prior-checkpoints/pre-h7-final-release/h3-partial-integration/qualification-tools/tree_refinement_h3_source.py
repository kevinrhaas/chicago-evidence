"""Strict binding for the official current-Dev integration, with H2 kept historical."""
import hashlib,json,subprocess
from pathlib import Path
W=Path('/workspace/work');R=W/'better-trees-refinement';A=R/'chicago/4d'
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load():
 p=json.loads((W/'tree-refinement-h3-source.json').read_text())
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==p['head']
 # Equality of the complete index to the pinned tree, without taking index.lock:
 # independent release readers may run concurrently while the source is frozen.
 assert subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',p['tree']],cwd=R).returncode==0
 assert not subprocess.check_output(['git','--no-optional-locks','status','--porcelain'],cwd=R).strip()
 for path,h in p['source_sha256'].items():assert digest(R/path)==h,path
 for path in p['source_absent']:assert not (R/path).exists(),path
 assert p['phase']=='official-current-dev-integration' and p['feature_changes_preserved']
 for key,expected in p['previous_proofs_sha256'].items():assert digest(W/key)==expected,key
 prior=json.loads((W/'tree-refinement-current-authored.json').read_text())
 assert prior['head']==p['previous_qualified_head']=='32e1dbc55d0d13e15d0f5255c9835efcbd44cf27'
 return p
