"""Settle the four canonical tickets and release only this run's exact lease."""
import datetime, hashlib, json, os, stat, subprocess
from pathlib import Path
from tree_refinement_h7_source import load, W, R, A
from vegetation_github_api_read import read

p = load()
m = json.loads((W/'tree-refinement-h7-final-merge-receipt.json').read_text())
assert m['complete'] and m['merged'] and m['pr']==2443 and m['head']==p['head']
pr = read('repos/kevinrhaas/chicago/pulls/2443')
assert pr['merged'] and pr['merge_commit_sha']==m['merge_sha'] and pr['head']['sha']==p['head'] and pr['base']['ref']=='dev'
statefile = W/'tree-refinement-state.json'
s = json.loads(statefile.read_text())
T = A/'tickets'
env = dict(os.environ)
for key in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):
    env.pop(key,None)
env.update(PATH='/workspace/work/node22/bin:'+env['PATH'],CHICAGO_TICKETS_DIR=str(T))
def git(*args,at=R):
    return subprocess.check_output(['git',*args],cwd=at,env=env,text=True).strip()
assert git('remote','get-url','origin',at=T).removesuffix('.git').endswith('kevinrhaas/chicago-tickets')
assert not git('status','--porcelain',at=T)
subprocess.run(['git','fetch','--quiet','origin','main'],cwd=T,env=env,check=True)
subprocess.run(['git','merge','--ff-only','origin/main'],cwd=T,env=env,check=True)
mirror = R/'site/4d/tickets.json'
if mirror.is_file() and mirror.stat().st_nlink>1:
    private = mirror.with_name(mirror.name+'.tree-refinement-h7-private')
    assert not private.exists()
    private.write_bytes(mirror.read_bytes())
    private.chmod(stat.S_IMODE(mirror.stat().st_mode))
    private.replace(mirror)
with (W/'tree-refinement-h7-final-settle.log').open('w') as out:
    subprocess.run(['node','tools/ticket.mjs','settle'],cwd=A,env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=180)
for ticket in s['tickets']:
    files = list(T.rglob(ticket+'-*.md'))
    assert len(files)==1
    raw = files[0].read_text()
    assert '\nstate: done\n' in raw and '\npr: 2443\n' in raw,ticket
assert not git('status','--porcelain',at=T)
lap = git('ls-remote','origin',s['lap_marker_ref'])
released = False
if lap:
    assert lap.split()[0]==s['lap_marker_oid'],'Never release a different lease'
    status = subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=A,env=env,capture_output=True,text=True)
    holder = s['lap_status'].strip().split(' — ')[-1]
    assert status.returncode in (0,3) and status.stdout.strip().endswith(holder)
    with (W/'tree-refinement-h7-final-lap-release.log').open('w') as out:
        out.write(status.stdout)
        out.flush()
        subprocess.run(['node','tools/ticket.mjs','lap','2443','--release'],cwd=A,env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=120)
    assert not git('ls-remote','origin',s['lap_marker_ref'])
    released = True
else:
    # The canonical sweeper may already have removed a merged PR's lease.
    # Preserve that observation without claiming this process released it.
    with (W/'tree-refinement-h7-final-lap-release.log').open('a') as out:
        out.write('Verified the task lap ref is already absent after the confirmed merge. No other lease was touched.\n')
assert not git('ls-remote','origin',s['lap_marker_ref'])
load()
out = {'complete':True,'pr':2443,'head':p['head'],'merge_sha':m['merge_sha'],'tickets_done':s['tickets'],
       'tickets_head':git('rev-parse','HEAD',at=T),'own_lap_released':released,'own_lap_absent_after':True,'app_source_unchanged':True,
       'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-final-settle-receipt.json').write_text(json.dumps(out,indent=2)+'\n')
s.update(stage='Merged to Dev; canonical tickets done; verify served Dev and publish evidence',merged=True,merge_sha=m['merge_sha'],lap_owned=False,tickets_done=s['tickets'])
statefile.write_text(json.dumps(s,indent=2)+'\n')
print(json.dumps(out))
