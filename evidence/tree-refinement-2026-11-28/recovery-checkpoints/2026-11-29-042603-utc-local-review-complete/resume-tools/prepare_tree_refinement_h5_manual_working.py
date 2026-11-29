"""Resolve the four additive integration conflicts; do not author a commit."""
import datetime,hashlib,json,os,subprocess
from pathlib import Path
from tree_refinement_h4_source import load,W,R,A
from vegetation_github_api_read import read
p=load();statefile=W/'tree-refinement-state.json';s=json.loads(statefile.read_text())
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
def git(*args,root=R,raw=False):
 out=subprocess.check_output(['git',*args],cwd=root,env=env)
 return out if raw else out.decode().strip()
assert read('repos/kevinrhaas/chicago/actions/runs/46214524132')['conclusion']=='cancelled'
if not s['lap_owned']:
 assert not git('ls-remote','origin',s['lap_marker_ref'])
 at=datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(minutes=1)
 with (W/'tree-refinement-h5-own-lap-reclaim.log').open('w') as out:
  subprocess.run(['node','tools/ticket.mjs','lap','2443','--by',s['owner']],cwd=A,env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=120)
 status=subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=A,env=env,text=True,capture_output=True)
 assert status.returncode==3 and s['owner']+' ' in status.stdout
 s.update(lap_owned=True,lap_marker_oid=git('ls-remote','origin',s['lap_marker_ref']).split()[0],lap_status=status.stdout,lap_started_utc_conservative=at.isoformat(),lap_expire_utc_conservative=(at+datetime.timedelta(hours=3)).isoformat(),lap_renew_by_utc=(at+datetime.timedelta(hours=2,minutes=20)).isoformat())
 statefile.write_text(json.dumps(s,indent=2)+'\n')
assert git('ls-remote','origin',s['lap_marker_ref']).split()[0]==s['lap_marker_oid']
pr=read('repos/kevinrhaas/chicago/pulls/2443');assert pr['head']['sha']==p['head'] and not pr['merged']
dev=git('ls-remote','origin','refs/heads/dev').split()[0]
subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',dev],cwd=R,env=env,check=True)
root=W/'tree-refinement-composition-native-a'
assert git('rev-parse','HEAD',root=root)==p['head']
assert git('write-tree',root=root)=='439e686937cf48b421dc3920df3c76ba89b629f9'
subprocess.run(['git','--no-optional-locks','diff','--quiet'],cwd=root,check=True)
subprocess.run(['git','reset','--hard',p['head']],cwd=root,env=env,check=True,stdout=subprocess.DEVNULL)
subprocess.run(['git','update-ref','refs/remotes/origin/dev',dev],cwd=root,check=True)
subprocess.run(['bash','chicago/4d/tools/setup-merge-drivers.sh'],cwd=root,env=env,check=True,stdout=subprocess.DEVNULL)
r=subprocess.run(['git','merge','--no-commit','--no-ff',dev],cwd=root,env=env,text=True,capture_output=True)
(W/'tree-refinement-h5-manual-merge-initial.log').write_text(r.stdout+r.stderr)
conflicts=git('diff','--name-only','--diff-filter=U',root=root).splitlines()
expected=['chicago/4d/data/liberties.json','chicago/4d/docs/LIBERTIES.md','chicago/4d/docs/ROADMAP.md','chicago/4d/docs/STATUS.md']
assert sorted(conflicts)==expected,conflicts
resolutions=[]
for path in expected[1:]:
 base=git('show',p['base']+':'+path,raw=True);own=git('show',p['head']+':'+path,raw=True);up=git('show',dev+':'+path,raw=True)
 if path.endswith('/LIBERTIES.md'):
  assert own.startswith(base);addition=own[len(base):];result=up+addition;mode='preserve upstream then append all four own declarations'
 else:
  assert own.endswith(base);addition=own[:-len(base)];result=addition+up;mode='preserve own prefix and every upstream byte'
 assert addition and result.count(addition)==1 and result.replace(addition,b'',1)==up
 (root/path).write_bytes(result)
 resolutions.append({'path':path,'mode':mode,'owned_addition_sha256':hashlib.sha256(addition).hexdigest(),'all_upstream_bytes_preserved':True})
subprocess.run(['git','checkout','--ours','--','chicago/4d/data/liberties.json'],cwd=root,check=True)
subprocess.run(['git','add','--',*expected],cwd=root,check=True)
assert not git('diff','--name-only','--diff-filter=U',root=root)
assert git('rev-parse','HEAD',root=root)==p['head']
record={'prepared_without_commit':True,'feature_head':p['head'],'feature_tree':p['tree'],'dev':dev,'workspace':str(root),'conflicts':conflicts,'resolutions':resolutions,'generated_liberties_pending_canonical_rederive':True,'canonical_prepare_complete':False,'official_lap_request_run':46214524132,'official_lap_conclusion':'cancelled while pending; no resulting head','owned_lap_oid':s['lap_marker_oid'],'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h5-manual-working-preparation.json').write_text(json.dumps(record,indent=2)+'\n')
s.update(stage='Four additive shared-document conflicts resolved without a commit; canonical regeneration and complete Native required before integration commit',manual_integration_preparation='tree-refinement-h5-manual-working-preparation.json')
statefile.write_text(json.dumps(s,indent=2)+'\n')
load();print(json.dumps(record))
