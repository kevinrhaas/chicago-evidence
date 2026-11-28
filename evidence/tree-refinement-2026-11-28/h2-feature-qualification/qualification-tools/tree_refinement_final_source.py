"""Strict source binding for final release diagnostics, independent of earlier proofs."""
import hashlib,json,subprocess
from pathlib import Path
W=Path('/workspace/work');R=W/'better-trees-refinement';A=R/'chicago/4d'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load():
 p=json.loads((W/'tree-refinement-final-source.json').read_text())
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==p['head']
 assert subprocess.check_output(['git','write-tree'],cwd=R,text=True).strip()==p['tree']
 assert not subprocess.check_output(['git','status','--porcelain'],cwd=R).strip()
 for path,h in p['source_sha256'].items():assert digest(R/path)==h,path
 for path in p['source_absent']:assert not (R/path).exists(),path
 previous=json.loads((W/'tree-refinement-release-authored.json').read_text())
 assert previous['head']==p['previous_qualified_head'] and previous['native_qualification_sha256']==p['previous_native_qualification_sha256']
 if p['phase']=='manual-current-dev-integration':
  qfile=W/p['local_native_qualification'];assert digest(qfile)==p['local_native_qualification_sha256']
  q=json.loads(qfile.read_text());assert q['complete'] and q['source_tree']==p['tree']
  auth=json.loads((W/p['local_authored']).read_text());assert auth['head']==p['head'] and auth['tree']==p['tree']
  assert auth['native_qualification_sha256']==p['local_native_qualification_sha256']
 return p
