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
manual_active_file=W/'tree-refinement-h7-manual-working-preparation.json'
manual_active=json.loads(manual_active_file.read_text()) if manual_active_file.exists() else None
patterns = ('tree-refinement-official-*', 'tree-refinement-current-run-*',
            'tree-refinement-dev-stage3-control-*', 'tree-refinement-dev-desktop1to4-control-*', 'tree-refinement-h7-*', 'tree-refinement-h8-*', 'tree-refinement-h9-*')
for pattern in patterns:
    for file in W.glob(pattern):
        if file.name.startswith('tree-refinement-h7-manual-canonical-') and file.suffix=='.log' and not (manual_active and manual_active['canonical_prepare_complete']):
            continue  # A running generation log is not a completed transcript.
        native_namespace=next((ns for ns in ('h9','h8') if file.name.startswith(f'tree-refinement-{ns}-')),'h7')
        if file.name.startswith(('tree-refinement-h7-','tree-refinement-h8-','tree-refinement-h9-')) and file.name.endswith('-driver.log') and not (W/f'tree-refinement-{native_namespace}-working-native-qualification.json').exists():
            continue  # Controllers can still append; original completed logs are retained below.
        if file.is_file() and file.suffix in ('.json', '.log', '.timings', '.md', '.patch', '.diff', '.diff3', '.mjs'):
            copy(file, Path('records')/file.name)
for name in ('tree-refinement-state.json', 'tree-refinement-active-retry-resume.json',
             'materialize_tree_refinement_official_tree.py',
             'prepare_tree_refinement_official_checkout.py',
             'observe_tree_refinement_official_lap_retry.py',
             'watch_tree_refinement_official_lap_retry.js',
             'take_tree_refinement_lap_after_official_push.py',
             'save_tree_refinement_official_progress.py'):
    copy(W/name, Path('resume')/name)
for file in [*W.glob('*tree_refinement*h7*.py'), *W.glob('*tree_refinement*h8*.py'), *W.glob('*tree_refinement*h8*.js'), *W.glob('*tree_refinement*h9*.py'), *W.glob('*tree_refinement*h9*.js'), W/'watch_tree_refinement_h7_ci.js',
             W/'tree_refinement_official_provenance.py', W/'pin_tree_refinement_official_source.py',
             W/'resume_tree_refinement_after_official_push.js',W/'prepare_tree_refinement_final_checkout.py',
             W/'pin_tree_refinement_final_official_source.py',W/'retain_tree_refinement_dev_desktop_control.js']:
    copy(file, Path('prepared-release-helpers')/file.name)
for native_namespace in ('h7','h8','h9'):
    for receipt in (W/f'tree-refinement-{native_namespace}-working-native').glob('part*.json'):
        part=json.loads(receipt.read_text())
        assert digest(part['log'])==part['log_sha256']
        for extension in ('.json','.log','.timings'):
            file=receipt.with_suffix(extension)
            if file.exists():copy(file,Path('completed-current-working-native-parts')/native_namespace/file.name)
for file in (W/'tree-refinement-h7-canonical-container-metadata').rglob('*'):
    if file.is_file():
        copy(file,Path('original-canonical-container-metadata')/file.relative_to(W/'tree-refinement-h7-canonical-container-metadata'))
copy(base/'README.md', Path('previous-checkpoint-readme.md'))
snapshot = {'pr': pr, 'active_request': request, 'active_run': run,
            'state': state, 'time_utc': now.isoformat(),
            'note': 'Read live refs first. Earlier proofs remain tied to their original source. No Dev merge or current-head full release pass is claimed.'}
(target/'live-snapshot.json').write_text(json.dumps(snapshot, indent=2)+'\n')
pin_file = W/'tree-refinement-h7-source.json'
pin = json.loads(pin_file.read_text()) if pin_file.exists() else None
if not pin or pin['head']!=pr['head']['sha']:
    for manual_name in ('tree-refinement-h9-manual-source.json','tree-refinement-h8-manual-source.json','tree-refinement-h7-manual-source.json'):
        manual_pin_file=W/manual_name
        manual_pin=json.loads(manual_pin_file.read_text()) if manual_pin_file.exists() else None
        if manual_pin and manual_pin['head']==pr['head']['sha']:pin=manual_pin;break
current_note = ''
manual_file = W/'tree-refinement-h7-manual-working-preparation.json'
if manual_file.exists():
    manual = json.loads(manual_file.read_text())
    patch = manual.get('recovery_patch')
    if patch and manual['from_head']==pr['head']['sha']:
        assert digest(W/patch['file']) == patch['sha256']
        current_note += f'''The pushed snow-integrated head is followed by an **uncommitted manual
integration** of newer Dev `{manual['dev']}`. The 1871 tree-generator source conflict
is resolved: retain the entrance/crossing clearance logic together with the new
street walls and 24 Huntoon Place ground trees. Both status-document additions survive.
The generated tree/furniture output is rebuilt, with 6693 street trees, 1326 young
and 24 additional ground trees. The working snapshot tree is
`{manual.get('resolved_working_snapshot_tree')}`; its full recovery patch is
`records/{patch['file']}` (SHA-256 `{patch['sha256']}`, {patch['bytes']} bytes).

This snapshot still requires canonical regeneration and complete Native **before
any manual application commit**. Running generation logs are deliberately not
presented as completed transcripts. No H7 release source is pinned and no nine-run
H7 release dispatch has been made. Earlier H7 helpers need adaptation to this
manual integration; do not run the prior automatic pin/continuation on a mid-merge
checkout. Preserve the actual own lap; do not queue another automatic lap.

'''
        candidate=manual.get('native_candidate_recovery_patch')
        if candidate:
            assert digest(W/candidate['file'])==candidate['sha256']
            current_note += f'''The later exact Native candidate is separately saved as
`records/{candidate['file']}`: tree `{candidate['exact_candidate_tree']}`,
SHA-256 `{candidate['sha256']}`. Its canonical regeneration, publication and source
audit are complete; the original 1471-check Native run is tracked separately.
The earlier resolved patch remains a pre-generation historical snapshot.

'''
if pin and pin['head'] == pr['head']['sha']:
    if pin['phase'].startswith('manual-'):
        current_note=f'''The exact manually authored source is pushed and pinned at
`{pin['head']}`, tree `{pin['tree']}`, Dev base `{pin['base']}`. Complete original
Native on that exact staged tree preceded the manual application commit; its
actual authored/push receipt and raw Native logs are retained. The two earlier
canonical updates remain correctly labelled as automation with real job logs.
Fresh source-bound release CI and published seasonal review remain separate
requirements before readiness or Dev merge. Read the persisted H7 dispatch
receipt before any request; never duplicate an already accepted run.
This saved manual source may predate later functional Dev changes. Reconcile the
live base through the normal canonical refresh before pinning the final H7 source
in the separate latest-release checkout; keep the manual source immutable.
'''
        h8_preparation=W/'tree-refinement-h8-working-source.json'
        if h8_preparation.exists() and not (W/'tree-refinement-h8-manual-source.json').exists():
            working=json.loads(h8_preparation.read_text());patch=working['recovery_patch']
            assert working['previous_head']==pin['head'] and digest(W/patch['file'])==patch['sha256']
            current_note+=f'''\nA separate **uncommitted** teardown-only harness fix is staged on tree
`{working['candidate_tree']}` in two isolated Native workspaces. Its exact patch
is `records/{patch['file']}` (SHA-256 `{patch['sha256']}`). It applies only the
same departing-page hold as the completed107-check desktop diagnostic, preserving
all prior tree source, original assertions and limits. Complete Native on this
new tree is mandatory before its own manual commit; prior-tree passes do not
qualify it. Read its current progress and actual qualification before resuming.
'''
        h9_preparation=W/'tree-refinement-h9-working-source.json'
        if h9_preparation.exists() and not (W/'tree-refinement-h9-manual-source.json').exists():
            working=json.loads(h9_preparation.read_text());patch=working['recovery_patch']
            assert working['previous_head']==pin['head'] and digest(W/patch['file'])==patch['sha256']
            current_note+=f'''\nThe completed canonical run 46254189200 pushed no source: inherited invalid UTF-8
elsewhere in ROADMAP prevents its pure-addition resolver from reading the file.
A separate **uncommitted** document-only resolution moves the verbatim owned
progress section to the end, preserving every pre-existing byte. Raw Git merge-file
on actual Dev `{working['actual_upstream']}` now combines cleanly and preserves
its complete document plus our exact section. Candidate tree
`{working['candidate_tree']}` is saved as `records/{patch['file']}`
(SHA-256 `{patch['sha256']}`). Its full original Native is tracked separately
and must finish before a manual commit. No application, assertion, CPU profile,
workflow or limit changes are involved. Preserve the pushed H8 source and all
earlier proofs; no old pass qualifies this candidate.
'''
    else:
        current_note = f'''The completed canonical update is pinned as H7 head `{pin['head']}`,
tree `{pin['tree']}`, integrated Dev `{pin['base']}`. Actual original workflow/job
logs, parent history, all owned paths, all upstream liberties and the newer
1871 snow/season changes are verified. Fresh release qualification is tracked
separately; the source pin alone is not a release pass.

Before any further request, inspect the retained `tree-refinement-h7-push-dispatch.json`
and bind its nine already accepted original run IDs. Do not duplicate them.
Continue their raw-log/artifact retention, actual supported preflight verdict,
canonical publication and eight individually inspected seasonal views. Earlier H6
passes and negatives retain their original source meaning.
'''
    for artifact_folder in ('tree-refinement-h7-final-ci', 'tree-refinement-h7-current-visuals'):
        for file in (W/artifact_folder).rglob('*'):
            if file.is_file():
                copy(file, Path('current-source-partial')/artifact_folder/file.relative_to(W/artifact_folder))
note = f'''# Better Trees — official integration progress saved

PR #2443 is **not merged**. Current pushed application head: `{pr['head']['sha']}`.
Saved at {now.isoformat()}; this snapshot is not a final release qualification.

{current_note}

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
budget, CPU mapping or time limit has been weakened. The later H8 cleanup source
and diagnostic have separate exact source records; final release smoke remains pending.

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
