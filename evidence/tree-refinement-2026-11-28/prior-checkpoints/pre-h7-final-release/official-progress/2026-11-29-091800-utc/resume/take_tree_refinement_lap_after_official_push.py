"""Take a new free lap after the canonical automation has pushed; never steal."""
import datetime,json,os,subprocess
from pathlib import Path
from vegetation_github_api_read import read
W=Path('/workspace/work');R=W/'better-trees-refinement';sfile=W/'tree-refinement-state.json';s=json.loads(sfile.read_text());name=s['official_lap_retry'];assert Path(name).name==name;qfile=W/name;q=json.loads(qfile.read_text())
pr=read('repos/kevinrhaas/chicago/pulls/2443');assert pr['draft'] and not pr['merged'] and pr['head']['sha']!=q.get('watch_from_head',q['from_head'])
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
ref='refs/heads/lap/pr-2443'
def remote():return subprocess.check_output(['git','ls-remote','origin',ref],cwd=R,env=env,text=True).strip()
assert not remote(),'Another holder owns the PR; never steal'
start=datetime.datetime.now(datetime.timezone.utc)
with (W/'tree-refinement-official-lap-after-push-take.log').open('w') as out:subprocess.run(['node','tools/ticket.mjs','lap','2443','--by',s['owner']],cwd=R/'chicago/4d',env=env,stdout=out,stderr=subprocess.STDOUT,check=True)
status=subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=R/'chicago/4d',env=env,capture_output=True,text=True);oid=remote().split()[0]
assert status.returncode==3 and s['owner']+' ' in status.stdout
at=start-datetime.timedelta(minutes=1)
s.update(lap_owned=True,lap_marker_ref=ref,lap_marker_oid=oid,lap_status=status.stdout,lap_started_utc_conservative=at.isoformat(),lap_expire_utc_conservative=(at+datetime.timedelta(hours=3)).isoformat(),lap_renew_by_utc=(at+datetime.timedelta(hours=2,minutes=20)).isoformat(),stage='Canonical official lap pushed a new head; draft restored and a new own lap held; verify/pin new source and run release qualification',official_lap_retry=qfile.name,handoff_complete=False)
sfile.write_text(json.dumps(s,indent=2)+'\n')
q.update(observed_new_head=pr['head']['sha'],draft_restored_after_push=True,new_owned_lap=oid,push_observed_utc=start.isoformat());qfile.write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps({'head':pr['head']['sha'],'draft':True,'lap':oid,'renew_by':s['lap_renew_by_utc']}))
