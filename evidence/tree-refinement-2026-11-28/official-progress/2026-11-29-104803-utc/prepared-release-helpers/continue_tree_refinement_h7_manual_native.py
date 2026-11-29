"""Continue the saved manual integration through canonical prep and original Native.

This controller never authors/pushes an application commit and never merges a PR.
The primary agent reviews its actual receipts and the original diagnostic control.
"""
import json,subprocess,sys,time
from pathlib import Path
W=Path('/workspace/work')
prep=W/'tree-refinement-h7-manual-working-preparation.json'
for attempt in range(240):
 q=json.loads(prep.read_text())
 if q['canonical_prepare_complete']:break
 progress=W/q.get('canonical_setup_recovery','tree-refinement-h7-manual-canonical-resume-progress.json')
 if progress.exists():
  rows=json.loads(progress.read_text())['rows']
  assert all(row['exit_code']==0 and not row['timed_out'] for row in rows),'Inspect original canonical-generation failure; never skip it'
 if attempt%6==0:print(json.dumps({'stage':'Awaiting complete original canonical regeneration; no Native verdict yet'}),flush=True)
 time.sleep(10)
else:raise AssertionError('Canonical source not ready; inspect retained progress')
commands=[('normalize-metadata',[str(W/'vegetation-venv/bin/python'),'normalize_tree_refinement_h7_metadata.py']),
          ('audit-preservation',['python','qualify_tree_refinement_h7_working_preservation.py']),
          ('prepare-native-reader',['python','prepare_tree_refinement_h7_native_workspace.py']),
          ('complete-native-before-manual-commit',['python','-u','run_tree_refinement_h7_working_native.py'])]
assert sys.argv[1:] in ([],['--after-audit'])
if sys.argv[1:]==['--after-audit']:
 normalized=json.loads((W/'tree-refinement-h7-canonical-metadata-normalization.json').read_text())
 audited=json.loads((W/'tree-refinement-h7-working-preservation.json').read_text())
 assert normalized['complete'] and audited['complete'] and normalized['after_tree']==audited['candidate_tree']==q['candidate_tree']
 commands=commands[2:]
for stage,command in commands:
 log=W/('tree-refinement-h7-'+stage+'-driver.log')
 assert not log.exists()
 print(json.dumps({'stage':stage,'command':command,'log':str(log)}),flush=True)
 with log.open('wb') as out:
  result=subprocess.run(command,cwd=W,stdout=out,stderr=subprocess.STDOUT)
 assert result.returncode==0,'Inspect '+str(log)
 print(json.dumps({'stage':stage,'complete':True}),flush=True)
print('Complete staged-source Native is ready for the primary agent to review before any manual application commit.',flush=True)
