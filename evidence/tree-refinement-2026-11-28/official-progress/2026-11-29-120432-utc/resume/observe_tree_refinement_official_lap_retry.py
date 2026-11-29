"""Read one current official-lap observation, without changing app refs."""
import datetime,json
from pathlib import Path
from vegetation_github_api_read import read
W=Path('/workspace/work');state=json.loads((W/'tree-refinement-state.json').read_text());name=state['official_lap_retry'];assert Path(name).name==name;q=json.loads((W/name).read_text())
assert q['accepted'] and q['inputs']=={'ref':'dev','inputs':{'only':'2443'}}
pr=read('repos/kevinrhaas/chicago/pulls/2443')
run=read(f'repos/kevinrhaas/chicago/actions/runs/{q["run_id"]}')
jobs=read(f'repos/kevinrhaas/chicago/actions/runs/{q["run_id"]}/jobs')
(W/'tree-refinement-official-lap-retry-jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
before=q.get('watch_from_head',q['from_head'])
r={'run_id':q['run_id'],'run_status':run['status'],'conclusion':run['conclusion'],'previous_head':before,'head':pr['head']['sha'],'head_changed':pr['head']['sha']!=before,'draft':pr['draft'],'merged':pr['merged'],'mergeable_state':pr['mergeable_state'],'jobs':[{k:v.get(k) for k in ('id','name','status','conclusion','runner_name')} for v in jobs['jobs']],'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-official-lap-retry-observation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
