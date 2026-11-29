"""Integrate later accepted Dev changes through GitHub's standard automated update."""
import datetime,hashlib,json,os,re,subprocess,time,urllib.request
from pathlib import Path
from tree_refinement_h5_source import load,W,R as manual_root
from vegetation_github_api_read import read
p=load();statefile=W/'tree-refinement-state.json';s=json.loads(statefile.read_text());target=W/'tree-refinement-h6-platform-update-request.json';assert not target.exists()
assert p['native_before_authored_integration_commit'] and s['head']==p['head'] and s['lap_owned']
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
def git(*a,root=manual_root,raw=False):
 data=subprocess.check_output(['git',*a],cwd=root,env=env)
 return data if raw else data.decode().strip()
def remote(ref):return git('ls-remote','origin',ref).split()[0]
assert remote(s['lap_marker_ref'])==s['lap_marker_oid']
pr=read('repos/kevinrhaas/chicago/pulls/2443');assert pr['draft'] and not pr['merged'] and pr['head']['sha']==p['head']
base=remote('refs/heads/dev');subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',base],cwd=manual_root,env=env,check=True)
result=subprocess.run(['git','merge-tree','--write-tree',p['head'],base],cwd=manual_root,env=env,text=True,capture_output=True)
(W/'tree-refinement-h6-merge-preparation.log').write_text(result.stdout+result.stderr);assert result.returncode==0,'Inspect any real conflict before requesting an update'
tree=result.stdout.splitlines()[0]
def delta(a,b,path):return [v for v in git('diff','--no-ext-diff','--unified=0',a,b,'--',path).splitlines() if (v.startswith(('+','-')) and not v.startswith(('+++','---'))) or v.startswith('Binary files ')]
lib='chicago/4d/data/liberties.json';report='chicago/4d/docs/measurements/source_use_coverage.md'
for path in git('diff','--name-only',p['base'],p['head']).splitlines():
 if path not in (lib,report):assert delta(p['base'],p['head'],path)==delta(base,tree,path),path
old=json.loads(git('show',p['base']+':'+lib));own=json.loads(git('show',p['head']+':'+lib));up=json.loads(git('show',base+':'+lib));combined=json.loads(git('show',tree+':'+lib))
byid=lambda d:{v['id']:v for v in d['liberties']}
ownids={k:v for k,v in byid(own).items() if k not in byid(old)};merged=byid(combined)
assert len(ownids)==4 and all(merged[k]==v for k,v in ownids.items()) and all(merged[k]==v for k,v in byid(up).items())
assert set(merged)==set(byid(up))|set(ownids) and combined['count']==up['count']+4
for path in p['exact_preserved_files']:assert git('show',p['head']+':'+path,raw=True)==git('show',tree+':'+path,raw=True),path
assert remote('refs/heads/dev')==base and remote('refs/heads/'+s['branch'])==p['head']
record={'pr':2443,'from_head':p['head'],'manual_native_tree':p['tree'],'dev_before_request':base,'expected_prepared_tree':tree,'owned_lap':s['lap_marker_oid'],'accepted':False,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Standard automated GitHub branch update for later accepted Dev email/visibility changes. Complete working Native preceded the manual H5 commit; no before-commit pass is invented for this platform-generated update. Fresh complete CI and published release checks are required on the resulting head.'}
target.write_text(json.dumps(record,indent=2)+'\n')
request=urllib.request.Request('https://api.github.com/repos/kevinrhaas/chicago/pulls/2443/update-branch',data=json.dumps({'expected_head_sha':p['head']}).encode(),method='PUT',headers={'Accept':'application/vnd.github+json','Content-Type':'application/json'})
with urllib.request.urlopen(request,timeout=30) as response:assert response.status==202;record.update(accepted=True,response=json.load(response))
target.write_text(json.dumps(record,indent=2)+'\n')
for attempt in range(30):
 pr=read('repos/kevinrhaas/chicago/pulls/2443')
 if pr['head']['sha']!=p['head']:break
 time.sleep(1)
else:raise AssertionError('Accepted update still pending; observe this request, never dispatch a blind duplicate')
head=pr['head']['sha'];assert pr['draft'] and not pr['merged'] and remote(s['lap_marker_ref'])==s['lap_marker_oid']
subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',head],cwd=manual_root,env=env,check=True)
assert git('show','-s','--format=%P',head).split()==[p['head'],base]
assert git('rev-parse',head+'^{tree}')==tree
root=W/'tree-refinement-composition-native-b'
assert git('rev-parse','HEAD',root=root)=='e16b16d95772db1b06b5a3346b63c0b7540a7466'
subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',p['tree']],cwd=root,check=True)
subprocess.run(['git','--no-optional-locks','diff','--quiet'],cwd=root,check=True)
subprocess.run(['git','reset','--hard',head],cwd=root,env=env,stdout=subprocess.DEVNULL,check=True)
subprocess.run(['git','update-ref','refs/remotes/origin/dev',base],cwd=root,check=True)
paths=set(p['source_sha256'])|set(p['source_absent'])|set(git('diff','--name-only',p['head'],head).splitlines())
present=sorted(v for v in paths if (root/v).is_file());absent=sorted(v for v in paths if not (root/v).exists())
counter="import fs from 'node:fs';import {declaredSteps} from './tools/measure_step_isolation.mjs';console.log(declaredSteps(fs.readFileSync('tools/check.sh','utf8')).length)"
ordinary=int(subprocess.check_output(['node','--input-type=module','-e',counter],cwd=root/'chicago/4d',env=env,text=True))
shared=len(re.findall(r'^every_part (?:step|selftest) ',(root/'chicago/4d/tools/check.sh').read_text(),re.M));assert shared>=p['every_part_steps']
previous=['tree-refinement-h5-source.json','tree-refinement-h5-authored-integration.json','tree-refinement-h5-working-native-qualification.json','tree-refinement-h5-working-preservation.json']
proof={'phase':'github-current-dev-integration','integration_method':'GitHub REST update-branch','integration_request':target.name,'head':head,'tree':tree,'base':base,'dev_at_pin':base,'previous_manual_head':p['head'],'previous_manual_tree':p['tree'],'previous_proofs_sha256':{n:hashlib.sha256((W/n).read_bytes()).hexdigest() for n in previous},'feature_changes_preserved':True,'exact_preserved_files':p['exact_preserved_files'],'source_sha256':{v:hashlib.sha256((root/v).read_bytes()).hexdigest() for v in present},'source_absent':absent,'declared_steps':ordinary,'every_part_steps':shared,'runtime_steps':ordinary+shared,'preflight_prefix':'tree-refinement-h6-final-preflight','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
proof_file=W/'tree-refinement-h6-source.json';assert not proof_file.exists();proof_file.write_text(json.dumps(proof,indent=2)+'\n')
record.update(observed_head=head,observed_tree=tree,observed_parents=[p['head'],base],exact_prepared_tree=True);target.write_text(json.dumps(record,indent=2)+'\n')
s.update(head=head,source_tree=tree,base=base,repo=str(root),source_receipt=proof_file.name,release_active_prefix='tree-refinement-h6',stage='Platform-updated current Dev source pinned; fresh complete current-head release qualification required',time_utc=proof['time_utc']);statefile.write_text(json.dumps(s,indent=2)+'\n')
load();print(json.dumps({k:v for k,v in record.items() if k!='response'}))
