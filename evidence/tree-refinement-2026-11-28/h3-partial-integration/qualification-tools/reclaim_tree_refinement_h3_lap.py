"""Take our draft integration result only after its official writer releases it."""
import datetime,json,os,subprocess,sys
from pathlib import Path
from vegetation_github_api_read import read
W=Path('/workspace/work');R=W/'better-trees-refinement';A=R/'chicago/4d'
observed=json.loads((W/'tree-refinement-h3-observed.json').read_text());head=observed['head']
statefile=W/'tree-refinement-state.json';state=json.loads(statefile.read_text())
assert head!=observed['previous_head']
pr=read('repos/kevinrhaas/chicago/pulls/2443');assert pr['state']=='open' and pr['draft'] and pr['head']['sha']==head
env=dict(os.environ)
for key in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(key,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
def remote(ref):return subprocess.check_output(['git','ls-remote','origin',ref],cwd=R,env=env,text=True).strip()
assert remote('refs/heads/'+state['branch']).split()[0]==head
if remote(state['lap_marker_ref']):
 status=subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=A,env=env,capture_output=True,text=True)
 print(json.dumps({'ready_to_reclaim':False,'reason':'An integration writer still holds the lap; no force or steal is used.','status':status.stdout.strip()}));raise SystemExit(4)
at=datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(minutes=1)
with (W/'tree-refinement-h3-own-lap-reclaim.log').open('w') as out:
 result=subprocess.run(['node','tools/ticket.mjs','lap','2443','--by',state['owner']],cwd=A,env=env,stdout=out,stderr=subprocess.STDOUT)
assert result.returncode==0,'A refused claim is never forced'
status=subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=A,env=env,capture_output=True,text=True)
assert status.returncode==3 and state['owner']+' ' in status.stdout
oid=remote(state['lap_marker_ref']).split()[0]
state.update(head=head,lap_owned=True,lap_marker_oid=oid,lap_status=status.stdout,lap_started_utc_conservative=at.isoformat(),
             lap_expire_utc_conservative=(at+datetime.timedelta(hours=3)).isoformat(),lap_renew_by_utc=(at+datetime.timedelta(hours=2,minutes=20)).isoformat(),
             stage='Official integration result protected by draft and own lap; pin and qualify the new source')
statefile.write_text(json.dumps(state,indent=2)+'\n')
receipt={'head':head,'previous_head':observed['previous_head'],'marker_oid':oid,'status':status.stdout,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h3-own-lap-reclaim.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
