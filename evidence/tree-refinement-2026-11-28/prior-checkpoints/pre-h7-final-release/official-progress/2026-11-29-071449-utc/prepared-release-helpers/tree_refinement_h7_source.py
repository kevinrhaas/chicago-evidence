"""Immutable final canonical source, independently gated after automation pushes."""
import hashlib
import json
import subprocess
from pathlib import Path
W = Path('/workspace/work')
R = W/'tree-refinement-official-current'
A = R/'chicago/4d'
def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
def load():
    p = json.loads((W/'tree-refinement-h7-source.json').read_text())
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip() == p['head']
    subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',p['tree']],cwd=R,check=True)
    assert not subprocess.check_output(['git','--no-optional-locks','status','--porcelain'],cwd=R).strip()
    assert p['phase'] in ('canonical-official-dev-integration','manual-current-dev-integration') and p['feature_changes_preserved']
    assert p['includes_1871_seasons_and_snow'] and p['all_upstream_liberties_preserved']
    for path, value in p['source_sha256'].items():
        assert digest(R/path) == value, path
    for path in p['source_absent']:
        assert not (R/path).exists(), path
    for name, value in p['previous_proofs_sha256'].items():
        assert digest(W/name) == value, name
    from tree_refinement_h6_source import load as previous_load
    previous = previous_load()
    assert previous['head'] == p['previous_head']
    from tree_refinement_official_provenance import verify
    if p['phase']=='canonical-official-dev-integration':
        q = verify(R, W, p['integration_receipt'])
        assert q['head'] == p['head'] and q['tree'] == p['tree'] and q['base'] == p['base']
    else:
        q=verify(R,W,p['official_history_receipt'])
        assert q['head']==p['previous_automation_head']
        authored=json.loads((W/p['current_manual_authored_integration']).read_text())
        native=json.loads((W/p['current_manual_native_qualification']).read_text())
        assert authored['complete'] and authored['pushed'] and authored['complete_native_before_commit']
        assert authored['head']==p['head'] and authored['tree']==p['tree']
        assert authored['parents']==[p['previous_automation_head'],p['base']]
        assert authored['native_qualification_sha256']==digest(W/p['current_manual_native_qualification'])
        assert native['complete'] and native['coverage32']==[1]*32 and native['candidate_tree']==p['tree']
        assert native['head_before_manual_commit']==p['previous_automation_head'] and native['dev']==p['base']
        assert native['unique_runtime_steps']==p['runtime_steps']
        assert subprocess.check_output(['git','show','-s','--format=%P',p['head']],cwd=R,text=True).split()==authored['parents']
    return p
