"""Final canonical head after the fully Native-qualified manual source save."""
import hashlib,json,subprocess
from pathlib import Path
W=Path('/workspace/work');R=W/'tree-refinement-latest-release';A=R/'chicago/4d'
def digest(path):
 with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load():
 p=json.loads((W/'tree-refinement-h7-source.json').read_text())
 assert p['phase']=='canonical-official-dev-integration' and p['feature_changes_preserved']
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==p['head']
 subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',p['tree']],cwd=R,check=True)
 assert not subprocess.check_output(['git','--no-optional-locks','status','--porcelain'],cwd=R).strip()
 for path,sha in p['source_sha256'].items():assert digest(R/path)==sha,path
 for path in p['source_absent']:assert not (R/path).exists(),path
 for name,sha in p['previous_proofs_sha256'].items():assert digest(W/name)==sha,name
 from tree_refinement_h8_manual_source import load as manual_load
 previous=manual_load()
 assert previous['head']==p['previous_manual_head'] and previous['tree']==p['previous_manual_tree']
 assert p['current_manual_native_qualification']==previous['current_manual_native_qualification']
 assert p['current_manual_authored_integration']==previous['current_manual_authored_integration']
 from tree_refinement_official_provenance import verify
 q=verify(R,W,p['integration_receipt'])
 assert q['previous_head']==previous['head'] and q['head']==p['head'] and q['tree']==p['tree'] and q['base']==p['base']
 assert p['includes_1871_seasons_and_snow'] and p['all_upstream_liberties_preserved']
 assert p['no_local_before_final_automation_commit_pass_claimed']
 return p
