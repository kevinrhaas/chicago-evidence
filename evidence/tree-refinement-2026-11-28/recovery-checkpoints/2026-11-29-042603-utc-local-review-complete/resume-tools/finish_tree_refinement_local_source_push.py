"""Finish only the already-authorized source pushes after the complete local gate."""
import datetime,json,subprocess,time
from pathlib import Path
W=Path('/workspace/work');qualification=W/'tree-refinement-h5-working-native-qualification.json';log=W/'tree-refinement-local-source-push-driver.log'
while not qualification.exists():
 rows=[json.loads(f.read_text()) for f in (W/'tree-refinement-h5-working-native').glob('part*.json')]
 assert not any(not r['passed'] and not r['timed_out'] for r in rows),'Actual Native failure needs investigation; source is not committed'
 driver=(W/'tree-refinement-h5-working-native-driver.log').read_text();assert 'Traceback (most recent call last)' not in driver,'Inspect the stopped Native supervisor'
 time.sleep(10)
q=json.loads(qualification.read_text());assert q['complete'] and q['coverage32']==[1]*32 and q['candidate_tree']=='9f5d54b7edd6bc790053ffc76a0847e2b0606a3b'
with log.open('w') as out:
 for script in ('commit_tree_refinement_h5_qualified_integration.py','update_tree_refinement_h6_on_github.py'):
  out.write('Starting '+script+'\n');out.flush()
  result=subprocess.run(['python',str(W/script)],stdout=out,stderr=subprocess.STDOUT)
  out.flush();assert result.returncode==0,'Inspect '+str(log)+'; an accepted mutation is never retried blindly'
record={'complete':True,'manual_native_complete':True,'manual_qualified_source_pushed':True,'standard_platform_updated_source_pushed':True,'actions_and_published_release_checks_still_required_before_merge':True,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-local-source-push-completion.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
