"""Observe the accepted original H8 full smoke without changing source or refs."""
import json,datetime
from pathlib import Path
from vegetation_github_api_read import read
W=Path('/workspace/work');q=json.loads((W/'tree-refinement-h8-full-desktop1to4-diagnostic-request.json').read_text())
assert q['accepted'] and q['post_attempted'] and not q['final_release_coverage']
run=read(f'repos/kevinrhaas/chicago/actions/runs/{q["run_id"]}')
jobs=read(f'repos/kevinrhaas/chicago/actions/runs/{q["run_id"]}/jobs?per_page=100')
assert run['head_sha']==q['head'] and run['head_branch']==q['inputs']['ref']
assert run['path']=='.github/workflows/chicago-4d-smoke.yml' and run['event']=='workflow_dispatch'
for name,value in [('run',run),('jobs',jobs)]:
 (W/f'tree-refinement-h8-full-desktop1to4-diagnostic-{name}.json').write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps({'run_id':run['id'],'head':run['head_sha'],'status':run['status'],'conclusion':run['conclusion'],
 'jobs':[{k:r[k] for k in ('id','name','status','conclusion')} for r in jobs['jobs']],
 'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}))
