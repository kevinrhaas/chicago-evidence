"""Verify the actual expected-head squash before settlement or preview claims."""
import datetime, hashlib, json, os, subprocess, time
from tree_refinement_h5_source import load, W, R
from vegetation_github_api_read import read

p=load()
guardfile=W/'tree-refinement-h5-final-merge-guard.json'
guard=json.loads(guardfile.read_text())
response=json.loads((W/'tree-refinement-h5-final-merge-response.json').read_text())
assert guard['complete'] and guard['pr']==2443 and guard['head']==p['head']
assert response['merged'] is True
sha=response['sha'];assert len(sha)==40 and all(x in '0123456789abcdef' for x in sha)
env=dict(os.environ)
for key in ('GH_TOKEN','GITHUB_TOKEN'):env.pop(key,None)
subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',sha],cwd=R,env=env,check=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=R,env=env,text=True).strip()
parents=git('show','-s','--format=%P',sha).split()
tree=git('rev-parse',sha+'^{tree}')
assert parents==[guard['dev']],'Actual squash parent must equal the freshly qualified Dev base'
assert tree==guard['qualified_composition_tree'],'Actual squash must equal the source-bound qualified current-Dev composition'
for attempt in range(3):
    pr=read('repos/kevinrhaas/chicago/pulls/2443')
    if pr['merged']:break
    time.sleep(2)
assert pr['merged'] and pr['merge_commit_sha']==sha and pr['head']['sha']==p['head'] and pr['base']['ref']=='dev'
(W/'tree-refinement-h5-final-merged-pr.json').write_text(json.dumps(pr,indent=2)+'\n')
out={'complete':True,'merged':True,'pr':2443,'url':'https://github.com/kevinrhaas/chicago/pull/2443',
     'head':p['head'],'source_tree':p['tree'],'merge_sha':sha,'merge_tree':tree,'merge_parents':parents,
     'merge_method':'squash','expected_head_matched':True,'equals_qualified_current_dev_composition':True,
     'qualified_with_complete_feature_gate_and_latest_integration_checks':True,
     'guard':'tree-refinement-h5-final-merge-guard.json','guard_sha256':hashlib.sha256(guardfile.read_bytes()).hexdigest(),
     'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h5-final-merge-receipt.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
