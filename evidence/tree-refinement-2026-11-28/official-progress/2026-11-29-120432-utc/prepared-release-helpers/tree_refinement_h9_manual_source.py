"""Immutable document relocation, fully Native-qualified before its commit."""
import datetime,hashlib,json,subprocess
from pathlib import Path
W=Path('/workspace/work');R=W/'tree-refinement-roadmap-native-a';A=R/'chicago/4d'
def digest(path):
 with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def load():
 p=json.loads((W/'tree-refinement-h9-manual-source.json').read_text());assert p['phase']=='manual-roadmap-conflict-resolution'
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==p['head']
 subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',p['tree']],cwd=R,check=True)
 assert not subprocess.check_output(['git','--no-optional-locks','status','--porcelain'],cwd=R).strip()
 for name,value in p['source_sha256'].items():assert digest(R/name)==value,name
 for name in p['source_absent']:assert not (R/name).exists(),name
 for name,value in p['previous_proofs_sha256'].items():assert digest(W/name)==value,name
 from tree_refinement_h8_manual_source import load as previous_load
 previous=previous_load();assert previous['head']==p['previous_head'] and previous['tree']==p['previous_tree']
 authored=json.loads((W/p['current_manual_authored_integration']).read_text());native=json.loads((W/p['current_manual_native_qualification']).read_text())
 assert authored['complete'] and authored['pushed'] and authored['complete_native_before_commit']
 assert authored['head']==p['head'] and authored['tree']==p['tree'] and authored['parents']==[previous['head']]
 assert authored['native_qualification_sha256']==digest(W/p['current_manual_native_qualification'])
 assert native['complete'] and native['coverage32']==[1]*32 and native['candidate_tree']==p['tree']
 assert native['head_before_manual_commit']==previous['head'] and native['unique_runtime_steps']==p['runtime_steps']
 assert subprocess.check_output(['git','show','-s','--format=%P',p['head']],cwd=R,text=True).split()==authored['parents']
 assert int(subprocess.check_output(['git','show','-s','--format=%ct',p['head']],cwd=R,text=True))>=int(datetime.datetime.fromisoformat(native['time_utc']).timestamp())
 assert p['feature_changes_preserved'] and p['no_existing_roadmap_byte_changed'] and p['own_section_wording_preserved']
 assert p['original_smoke_assertions_caps_cpu_profiles_and_workflow_files_preserved']
 return p
