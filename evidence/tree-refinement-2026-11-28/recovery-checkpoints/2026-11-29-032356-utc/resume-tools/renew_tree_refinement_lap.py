"""Renew only this task's verified, exact live PR lease without releasing it."""
import datetime,json,os,subprocess
from pathlib import Path
W=Path('/workspace/work');R=W/'better-trees-refinement';A=R/'chicago/4d'
p=W/'tree-refinement-state.json';s=json.loads(p.read_text());assert s['pr']==2443 and s['lap_owned']
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
def status():return subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=A,env=env,capture_output=True,text=True)
def oid():return subprocess.check_output(['git','ls-remote','origin',s['lap_marker_ref']],cwd=R,env=env,text=True).split()[0]
before=status();assert before.returncode==3 and s['owner']+' ' in before.stdout
assert oid()==s['lap_marker_oid'],'Never renew another marker'
old_holder=s['lap_status'].strip().split(' — ')[-1]
assert before.stdout.strip().endswith(old_holder),'The existing owner must still be exact'
old_oid=s['lap_marker_oid'];stamp=datetime.datetime.now(datetime.timezone.utc);stem='tree-refinement-own-lap-renew-'+stamp.strftime('%H%M%S');log=W/(stem+'.log')
with log.open('w') as f:
 subprocess.run(['node','tools/ticket.mjs','lap','2443','--force','--by',s['owner']],cwd=A,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
after=status();new_oid=oid();assert after.returncode==3 and s['owner']+' ' in after.stdout and new_oid!=old_oid
at=stamp-datetime.timedelta(minutes=1)
s.update(lap_marker_oid=new_oid,lap_status=after.stdout,lap_started_utc_conservative=at.isoformat(),lap_expire_utc_conservative=(at+datetime.timedelta(hours=3)).isoformat(),lap_renew_by_utc=(at+datetime.timedelta(hours=2,minutes=20)).isoformat())
p.write_text(json.dumps(s,indent=2)+'\n')
receipt={'pr':2443,'verified_exact_live_own_marker_before':old_oid,'previous_owner':old_holder,'renewed_marker':new_oid,'status_after':after.stdout,'renew_by_utc':s['lap_renew_by_utc'],'log':str(log),'time_utc':stamp.isoformat(),'scope':'Renew this run’s own lap. No ticket claim is taken and the PR lease is never released.'}
(W/(stem+'.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
