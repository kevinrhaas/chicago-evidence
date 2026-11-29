"""Save source-bound progress to our existing evidence scope, without Actions."""
import datetime
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path
from vegetation_github_api_read import read

W = Path('/workspace/work')
repo = W/'chicago-evidence'
scope = Path('evidence/tree-refinement-2026-11-28')
env = dict(os.environ)
for key in ('GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR'):
    env.pop(key, None)
def git(*args):
    return subprocess.check_output(['git', *args], cwd=repo, env=env, text=True).strip()
def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
assert not git('status', '--porcelain')
subprocess.run(['git', 'fetch', '--quiet', 'origin', 'main'], cwd=repo, env=env, check=True)
subprocess.run(['git', 'merge', '--ff-only', 'origin/main'], cwd=repo, env=env, check=True, stdout=subprocess.DEVNULL)
base = repo/scope
old = json.loads((base/'manifest.json').read_text())
assert old['pr'] == 2443 and not old.get('merged', False)
for rel, row in old['files'].items():
    assert digest(base/rel) == row['sha256'], rel
now = datetime.datetime.now(datetime.timezone.utc)
pr = read('repos/kevinrhaas/chicago/pulls/2443')
assert not pr['merged'] and pr['base']['ref'] == 'dev'
state = json.loads((W/'tree-refinement-state.json').read_text())
request = json.loads((W/state['official_lap_retry']).read_text())
run = read(f'repos/kevinrhaas/chicago/actions/runs/{request["run_id"]}')
folder = Path('official-progress')/now.strftime('%Y-%m-%d-%H%M%S-utc')
target = base/folder
target.mkdir(parents=True, exist_ok=False)
def copy(source, rel):
    dest = target/rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    assert digest(source) == digest(dest)
patterns = ('tree-refinement-official-*', 'tree-refinement-current-run-*',
            'tree-refinement-dev-stage3-control-*')
for pattern in patterns:
    for file in W.glob(pattern):
        if file.is_file() and file.suffix in ('.json', '.log'):
            copy(file, Path('records')/file.name)
for name in ('tree-refinement-state.json', 'tree-refinement-active-retry-resume.json',
             'materialize_tree_refinement_official_tree.py',
             'prepare_tree_refinement_official_checkout.py',
             'observe_tree_refinement_official_lap_retry.py',
             'watch_tree_refinement_official_lap_retry.js',
             'take_tree_refinement_lap_after_official_push.py',
             'save_tree_refinement_official_progress.py'):
    copy(W/name, Path('resume')/name)
for file in [*W.glob('*tree_refinement*h7*.py'), W/'watch_tree_refinement_h7_ci.js',
             W/'tree_refinement_official_provenance.py', W/'pin_tree_refinement_official_source.py']:
    copy(file, Path('prepared-release-helpers')/file.name)
copy(base/'README.md', Path('previous-checkpoint-readme.md'))
snapshot = {'pr': pr, 'active_request': request, 'active_run': run,
            'state': state, 'time_utc': now.isoformat(),
            'note': 'Read live refs first. Earlier proofs remain tied to their original source. No Dev merge or current-head full release pass is claimed.'}
(target/'live-snapshot.json').write_text(json.dumps(snapshot, indent=2)+'\n')
note = f'''# Better Trees — official integration progress saved

PR #2443 is **not merged**. Current pushed application head: `{pr['head']['sha']}`.
Saved at {now.isoformat()}; this snapshot is not a final release qualification.

The canonical lap run 46226007617 pushed the large Dev integration from H6 to
`f485d11f138801a80e74d1951a4a52b15d91df90`. Its completed raw job log and exact commit
metadata are retained. All 31 original owned files survived, with only canonical
liberty counts and source-coverage counts adapting to upstream. The intermediate
head predates the later 1871 season/snow changes.

The already accepted scoped retry is run {request['run_id']}, currently
`{run['status']}` / `{run['conclusion']}`. Its request is persisted; never send a
duplicate while it is pending. Read the live PR and request before acting. The
active run restores draft and takes a fresh free own lap after its push; the saved
watcher is available after reconciling live state. While
eligible for the official lap the PR can be non-draft and its own lap released;
this does not mean the final published release gates have passed.

The new owned checkout exhausted disk during an uncached hard reset. Only its
working-tree materialization was removed; Git metadata/fetched commits, all
immutable sources, and all pushed source/evidence were retained. The recovery
uses exact Git blobs and shares only unchanged fixed binary inputs. Editable
source, gzip containers, workbooks and publisher outputs remain private. Original
file modes are preserved, and shared inodes are never chmodded. The setup
negative and actual recovery receipts are kept, without a fabricated test pass.

H6 has full Native (1468 checks), all 15 stock reports and eight individually
viewed seasonal images saved in the previous checkpoint. Its complete smoke is
red: six blob texture fetch failures during a version/default reload. The local
stage-3 diagnostic hit its unchanged outer cap and has no complete verdict.
Accepted Dev stage-3 control run 46231461067 is recorded separately. No assertion,
budget, CPU mapping or time limit has been weakened, and no source fix is claimed.

Next: observe the existing official request, preserve current Dev including snow,
materialize/pin its exact new source and actual canonical-run provenance. Run
fresh complete Native, original published smoke at both viewports, original stock
reports, preflight and all four seasonal views at both sizes. Inspect all eight
images, investigate any genuine remaining failure, then fresh expected-head
guard, squash PR to Dev, verify actual parent/tree, settle four canonical tickets,
release only the exact own marker, verify served Dev and save final evidence.
No production promotion. No subagents. Do not modify/reset the immutable H4/H5/H6
or protected earlier seasons checkout.

Prepared H7 helpers are retained separately. Unless an actual H7 source proof
exists, these are preparation only, with no final-head or qualification claim.
'''
(target/'README.md').write_text(note)
(base/'README.md').write_text(note+'\nLatest detailed snapshot: ['+str(folder)+']('+str(folder)+'/README.md).\n\nEarlier complete proofs and raw records remain in their original source-labelled folders.\n')
files = {str(file.relative_to(base)): {'sha256': digest(file), 'bytes': file.stat().st_size}
         for file in sorted(base.rglob('*')) if file.is_file() and file != base/'manifest.json'}
(base/'manifest.json').write_text(json.dumps({'phase': 'official-integration-in-progress',
    'pr': 2443, 'head': pr['head']['sha'], 'merged': False, 'files': files,
    'time_utc': now.isoformat()}, indent=2)+'\n')
subprocess.run(['git', 'add', '--sparse', '--', str(scope)], cwd=repo, env=env, check=True)
assert all(name.startswith(str(scope)+'/') for name in git('diff', '--cached', '--name-only').splitlines())
subprocess.run(['git', 'commit', '-q', '-m', 'Save Better Trees canonical integration and checkout recovery progress'], cwd=repo, env=env, check=True)
subprocess.run(['git', 'push', 'origin', 'HEAD:main'], cwd=repo, env=env, check=True)
head = git('rev-parse', 'HEAD')
assert git('ls-remote', 'origin', 'refs/heads/main').split()[0] == head
receipt = {'complete': True, 'pushed': True, 'evidence_commit': head,
           'application_head': pr['head']['sha'], 'active_run': request['run_id'],
           'url': 'https://github.com/kevinrhaas/chicago-evidence/tree/'+head+'/'+str(scope/folder),
           'time_utc': now.isoformat()}
(W/'tree-refinement-official-progress-evidence.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt), flush=True)
