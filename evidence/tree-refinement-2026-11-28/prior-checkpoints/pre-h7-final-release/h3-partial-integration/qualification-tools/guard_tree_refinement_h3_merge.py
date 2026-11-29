"""Read-only final release guard. It never merges, changes source, or releases a lease."""
import datetime, hashlib, json, os, subprocess
from pathlib import Path
from tree_refinement_h3_source import load, W, R, A
from vegetation_github_api_read import read
from vegetation_exact_note_folds import verify_folds

p = load()
checks = {}
for suffix in ('native','smoke','stock-grid','visual','auxiliary'):
    path = W/f'tree-refinement-h3-final-{suffix}-qualification.json'
    q = json.loads(path.read_text())
    assert q['complete'] and q['head']==p['head'] and q['source_tree']==p['tree'],suffix
    checks[suffix] = {'path':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
native = json.loads((W/checks['native']['path']).read_text())
manual = W/'tree-refinement-h3-final-manual-visual-review.json'
q = json.loads(manual.read_text())
assert q['complete'] and q['head']==p['head'] and q['source_tree']==p['tree']
checks['manual_visual_review'] = {'path':manual.name,'sha256':hashlib.sha256(manual.read_bytes()).hexdigest()}
preflight = W/'tree-refinement-h3-final-preflight-part2of32.json'
q = json.loads(preflight.read_text())
assert q['passed'] and q['exit_code']==0 and not q['timed_out'] and q['head']==p['head'] and q['source_tree']==p['tree']
checks['preflight'] = {'path':preflight.name,'sha256':hashlib.sha256(preflight.read_bytes()).hexdigest()}
index = json.loads((W/'tree-refinement-h3-final-ci-index.json').read_text())
assert index['head']==p['head'] and not index['missing_required_automatic']
assert all(r['status']=='completed' and r['conclusion']=='success' for r in index['runs'].values())
env = dict(os.environ)
for key in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):
    env.pop(key,None)
env['PATH'] = '/workspace/work/node22/bin:'+env['PATH']
def git(*args):
    return subprocess.check_output(['git',*args],cwd=R,env=env,text=True).strip()
s = json.loads((W/'tree-refinement-state.json').read_text())
refs = dict(line.split()[::-1] for line in git('ls-remote','origin','refs/heads/dev','refs/pull/2443/head','refs/pull/2443/merge',s['lap_marker_ref']).splitlines())
assert refs['refs/pull/2443/head']==p['head']
assert s['lap_owned'] and refs[s['lap_marker_ref']]==s['lap_marker_oid']
status = subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=A,env=env,capture_output=True,text=True)
holder = s['lap_status'].strip().split(' — ')[-1]
assert status.returncode==3 and status.stdout.strip().endswith(holder)
merge = refs['refs/pull/2443/merge']
subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',merge],cwd=R,env=env,check=True)
parents = git('show','-s','--format=%P',merge).split()
assert parents == [refs['refs/heads/dev'],p['head']]
tree = git('rev-parse',merge+'^{tree}')
assert tree==native['actual_checkout_tree'],'Current merge must equal the actual green CI merge tree'
fold = verify_folds(R,p['tree'],tree)
pr = read('repos/kevinrhaas/chicago/pulls/2443')
assert pr['state']=='open' and not pr['draft'] and not pr['merged']
assert pr['head']['sha']==p['head'] and pr['base']['ref']=='dev'
assert pr['base']['repo']['full_name']=='kevinrhaas/chicago' and pr['head']['repo']['full_name']=='kevinrhaas/chicago'
# REST base.sha is a PR snapshot, and remains at D4 after the official F fold.
# The fresh remote Dev ref and actual synthetic merge parents above establish
# current composition; no stale snapshot is substituted for the live base.
assert pr['merge_commit_sha']==merge
assert pr['mergeable'] is True and pr['mergeable_state']=='clean',pr['mergeable_state']
assert not any(label['name']=='hold' for label in pr['labels'])
out = {'complete':True,'pr':2443,'head':p['head'],'head_tree':p['tree'],'dev':refs['refs/heads/dev'],
       'actual_green_ci_merge':native['actual_checkout'],'current_merge':merge,'qualified_composition_tree':tree,
       'only_exact_official_folds':fold,'qualifications':checks,'workflow_ids':{n:r['id'] for n,r in index['runs'].items()},
       'owned_lap':{'ref':s['lap_marker_ref'],'oid':s['lap_marker_oid'],'holder':holder,'status':status.stdout.strip()},
       'pr_mergeable_state':pr['mergeable_state'],'pr_base_sha_snapshot':pr['base']['sha'],'live_base_bound_by_actual_merge_parents':True,'scope':'Fresh read-only guard before expected-head squash into dev. No production operation.',
       'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h3-final-merge-guard.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ('qualifications','workflow_ids','only_exact_official_folds')}))
