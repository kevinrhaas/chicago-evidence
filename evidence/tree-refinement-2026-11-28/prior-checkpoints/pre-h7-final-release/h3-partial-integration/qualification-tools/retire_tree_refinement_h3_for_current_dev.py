"""Retire only this PR's superseded H3 CI; preserve every real result."""
import datetime,json,urllib.request,urllib.error
from pathlib import Path
from vegetation_github_api_read import read
from tree_refinement_h3_source import load,W
p=load();push=json.loads((W/'tree-refinement-h3-push-dispatch.json').read_text())
assert push['head']==p['head'] and push['pr']==2443
target=W/'tree-refinement-h3-ci-retirement.json';assert not target.exists()
rows=[]
for name,runid in push['ci_runs'].items():
 r=read(f'repos/kevinrhaas/chicago/actions/runs/{runid}')
 j=read(f'repos/kevinrhaas/chicago/actions/runs/{runid}/jobs?per_page=100')
 assert r['head_sha']==p['head'] and r['head_branch']==push['branch']
 assert j['total_count']==len(j['jobs']) and all(x['head_sha']==p['head'] and x['run_id']==runid for x in j['jobs'])
 rows.append({'name':name,'run':r,'jobs':j['jobs']})
failures=[{'name':r['name'],'job_id':j['id'],'conclusion':j['conclusion']} for r in rows for j in r['jobs'] if j['status']=='completed' and j['conclusion'] not in ('success','skipped','neutral')]
out={'head':p['head'],'source_tree':p['tree'],'pr':2443,'new_functional_dev':'82d4c73b213099a698bf4d01502444a02ec81dc8','reason':'Dev merged T-3816 fire crowds after H3 qualification began, changing shared Main/crowd/fire modules and adding gate checks. The new composition needs fresh qualification; H3 results stay bound to H3.','rows':rows,'actual_failures_before_cancellation':failures,'cancel_requests':[],'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
target.write_text(json.dumps(out,indent=2)+'\n');assert not failures, failures
for row in rows:
 r=row['run']
 if r['status']=='completed':continue
 request=urllib.request.Request(f"https://api.github.com/repos/kevinrhaas/chicago/actions/runs/{r['id']}/cancel",data=b'{}',method='POST',headers={'Accept':'application/vnd.github+json','Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(request,timeout=30) as response:assert response.status==202
  action={'name':row['name'],'run_id':r['id'],'head':p['head'],'accepted':True}
 except urllib.error.HTTPError as error:
  if error.code!=409:raise
  latest=read(f"repos/kevinrhaas/chicago/actions/runs/{r['id']}");assert latest['status']=='completed'
  action={'name':row['name'],'run_id':r['id'],'head':p['head'],'already_completed':latest['conclusion']}
 out['cancel_requests'].append(action);target.write_text(json.dumps(out,indent=2)+'\n')
out['complete']=True;out['cancellation_is_not_a_test_failure']=True
target.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'retired':p['head'],'cancelled':out['cancel_requests'],'actual_failures_before_cancellation':failures}))
