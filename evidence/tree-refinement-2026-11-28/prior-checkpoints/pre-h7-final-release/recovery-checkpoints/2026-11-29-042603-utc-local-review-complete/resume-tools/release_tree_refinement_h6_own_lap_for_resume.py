"""Release only this task's verified PR lap after saving a resumable draft."""
import datetime,json,os,subprocess
from pathlib import Path
from tree_refinement_h6_source import load,W
from vegetation_github_api_read import read
p=load();sfile=W/'tree-refinement-state.json';s=json.loads(sfile.read_text())
receipt=W/'tree-refinement-h6-resume-lap-release.json';assert not receipt.exists()
pr=read('repos/kevinrhaas/chicago/pulls/2443')
assert pr['draft'] and not pr['merged'] and pr['head']['sha']==p['head']
assert 'resume' in {v['name'] for v in pr['labels']}
assert s['lap_owned'] and s['lap_marker_ref']=='refs/heads/lap/pr-2443'
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
root=W/'better-trees-refinement';app=root/'chicago/4d'
def remote():return subprocess.check_output(['git','ls-remote','origin',s['lap_marker_ref']],cwd=root,env=env,text=True).strip()
before=remote();assert before.split()[0]==s['lap_marker_oid'],'Never release another marker'
status=subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=app,env=env,capture_output=True,text=True)
assert status.returncode==3 and status.stdout.strip().endswith(s['lap_status'].strip().split(' — ')[-1])
log=W/'tree-refinement-h6-resume-lap-release.log'
with log.open('w') as out:subprocess.run(['node','tools/ticket.mjs','lap','2443','--release'],cwd=app,env=env,stdout=out,stderr=subprocess.STDOUT,check=True)
after=remote();assert not after or after.split()[0]!=s['lap_marker_oid']
record={'complete':True,'head':p['head'],'verified_exact_own_marker_before':s['lap_marker_oid'],'canonical_release_command':True,'own_marker_absent_after':True,'remote_after':after,'other_markers_untouched':True,'reason':'Draft source and complete Native proof pushed; remaining current-head CI and release checks handed on through resume.','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
receipt.write_text(json.dumps(record,indent=2)+'\n')
s.update(lap_owned=False,lap_status='released own marker for resume; '+('remote free' if not after else 'a different marker is now present'),stage='Source and complete local proof saved; draft handed on for current-head CI and remaining release checks',resume_lap_release=receipt.name,time_utc=record['time_utc'])
sfile.write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(record))
