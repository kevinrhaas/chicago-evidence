"""Pin the actual completed canonical lap, not a simulated/prepared merge tree."""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from tree_refinement_h6_source import load as load_previous, W
from vegetation_github_api_read import read
from tree_refinement_official_provenance import verify

head, final_run, final_job = sys.argv[1:]
final_run, final_job = int(final_run), int(final_job)
root = W/'tree-refinement-official-current'
env = dict(os.environ)
for name in ('GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR'):
    env.pop(name, None)
env['PATH'] = str(W/'node22/bin')+':'+env['PATH']
previous = load_previous()
def git(*args, raw=False):
    value = subprocess.check_output(['git', *args], cwd=root, env=env)
    return value if raw else value.decode().strip()
def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
assert git('rev-parse', 'HEAD') == head
assert not git('--no-optional-locks', 'status', '--porcelain')
pr = read('repos/kevinrhaas/chicago/pulls/2443')
assert pr['head']['sha'] == head and pr['draft'] and not pr['merged']
assert git('ls-remote', 'origin', 'refs/heads/steward/t3740-t3833-t3834-t3835-tree-refinement').split()[0] == head
assert head != 'f485d11f138801a80e74d1951a4a52b15d91df90', 'The intermediate lap predates snow'
links = [(previous['head'], 'f485d11f138801a80e74d1951a4a52b15d91df90',
          46226007617, 141234377152, 'tree-refinement-official-large-dev-lap-job.log'),
         ('f485d11f138801a80e74d1951a4a52b15d91df90', head,
          final_run, final_job, 'tree-refinement-official-final-lap-job.log')]
chain = []
for old, current, run_id, job_id, logfile in links:
    run = read(f'repos/kevinrhaas/chicago/actions/runs/{run_id}')
    job = read(f'repos/kevinrhaas/chicago/actions/jobs/{job_id}')
    runfile = f'tree-refinement-h7-canonical-run-{run_id}.json'
    jobfile = f'tree-refinement-h7-canonical-job-{job_id}.json'
    for name, data in ((runfile, run), (jobfile, job)):
        (W/name).write_text(json.dumps(data, indent=2)+'\n')
    parents = git('show', '-s', '--format=%P', current).split()
    assert len(parents) == 2 and parents[0] == old
    chain.append({'from_head': old, 'head': current,
        'tree': git('rev-parse', current+'^{tree}'), 'base': parents[1],
        'run_id': run_id, 'job_id': job_id, 'run_record': runfile,
        'job_record': jobfile, 'job_log': logfile,
        'records_sha256': {name: digest(W/name) for name in (runfile, jobfile, logfile)}})
base = chain[-1]['base']
assert subprocess.run(['git', 'merge-base', '--is-ancestor',
    'ac5a358d5de72832c53a54e83d4310f62ee27486', base], cwd=root).returncode == 0, '1871 snow integration missing'
live_dev = git('ls-remote', 'origin', 'refs/heads/dev').split()[0]
subprocess.run(['git', 'fetch', '--quiet', '--no-write-fetch-head', '--refmap=', 'origin', live_dev], cwd=root, env=env, check=True)
from vegetation_exact_note_folds import verify_folds
later_folds = verify_folds(root, base, live_dev)
tree = git('rev-parse', head+'^{tree}')
receipt = {'complete': True, 'method': 'canonical .github/steward/pr-lap.sh',
    'previous_head': previous['head'], 'head': head, 'tree': tree, 'base': base,
    'chain': chain, 'live_dev_at_pin': live_dev, 'later_exact_folds': later_folds,
    'no_local_before_automation_commit_pass_claimed': True,
    'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
name = 'tree-refinement-h7-official-integration.json'
assert not (W/name).exists()
(W/name).write_text(json.dumps(receipt, indent=2)+'\n')
verify(root, W, name)

# Every original functional hunk and exact tree file must survive. Canonical
# generators adapt only the structured liberty count and source-coverage row.
def delta(a, b, path):
    return [line for line in git('diff', '--no-ext-diff', '--unified=0', a, b, '--', path).splitlines()
            if (line.startswith(('+', '-')) and not line.startswith(('+++', '---')))
            or line.startswith('Binary files ')]
owned = git('diff', '--name-only', previous['base'], previous['head']).splitlines()
assert set(git('diff', '--name-only', base, head).splitlines()) == set(owned)
liberty = 'chicago/4d/data/liberties.json'
coverage = 'chicago/4d/docs/measurements/source_use_coverage.md'
for path in owned:
    if path not in (liberty, coverage):
        assert delta(previous['base'], previous['head'], path) == delta(base, head, path), path
def byid(ref):
    data = json.loads(git('show', ref+':'+liberty))
    return data, {row['id']: row for row in data['liberties']}
_, old_ids = byid(previous['base'])
_, own_ids = byid(previous['head'])
up, up_ids = byid(base)
combined, combined_ids = byid(head)
own = {key: value for key, value in own_ids.items() if key not in old_ids}
assert len(own) == 4 and combined_ids == {**up_ids, **own}
assert combined['count'] == len(combined_ids) == up['count']+4
for key in combined:
    if key not in ('count', 'liberties'):
        assert combined[key] == up[key]
a = git('show', base+':'+coverage).splitlines()
b = git('show', head+':'+coverage).splitlines()
assert len(a) == len(b)
assert [(x,y) for x,y in zip(a,b) if x != y] == [
    (f"| liberties (structured citations) | {up['count']} | 0 | 0 |",
     f"| liberties (structured citations) | {combined['count']} | 0 | 0 |")]
for path in previous['exact_preserved_files']:
    assert git('show', previous['head']+':'+path, raw=True) == (root/path).read_bytes(), path

paths = set(previous['source_sha256']) | set(previous['source_absent']) | set(git('diff', '--name-only', previous['head'], head).splitlines())
present = sorted(path for path in paths if (root/path).is_file())
absent = sorted(path for path in paths if not (root/path).exists())
counter = "import fs from 'node:fs';import{declaredSteps}from'./tools/measure_step_isolation.mjs';console.log(declaredSteps(fs.readFileSync('tools/check.sh','utf8')).length)"
ordinary = int(subprocess.check_output(['node', '--input-type=module', '-e', counter], cwd=root/'chicago/4d', env=env, text=True))
every = len(re.findall(r'^every_part (?:step|selftest) ', (root/'chicago/4d/tools/check.sh').read_text(), re.M))
proofs = ['tree-refinement-h6-source.json', 'tree-refinement-h5-source.json',
    'tree-refinement-h5-authored-integration.json', 'tree-refinement-h5-working-native-qualification.json',
    'tree-refinement-h5-working-preservation.json', name]
proof = {'phase': 'canonical-official-dev-integration',
    'integration_method': 'canonical .github/steward/pr-lap.sh', 'integration_receipt': name,
    'head': head, 'tree': tree, 'base': base, 'dev_at_pin': live_dev,
    'previous_manual_head': previous['previous_manual_head'],
    'previous_manual_tree': previous['previous_manual_tree'], 'previous_head': previous['head'],
    'previous_proofs_sha256': {name: digest(W/name) for name in proofs},
    'feature_changes_preserved': True, 'owned_files': owned,
    'exact_preserved_files': previous['exact_preserved_files'],
    'own_liberties_preserved': sorted(own), 'all_upstream_liberties_preserved': True,
    'compiled_liberty_count': combined['count'], 'includes_1871_seasons_and_snow': True,
    'source_sha256': {path: digest(root/path) for path in present}, 'source_absent': absent,
    'declared_steps': ordinary, 'every_part_steps': every, 'runtime_steps': ordinary+every,
    'preflight_prefix': 'tree-refinement-h7-final-preflight',
    'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
proof_file = W/'tree-refinement-h7-source.json'
assert not proof_file.exists()
proof_file.write_text(json.dumps(proof, indent=2)+'\n')
subprocess.run(['git', 'update-ref', 'refs/remotes/origin/dev', base], cwd=root, env=env, check=True)
statefile = W/'tree-refinement-state.json'
state = json.loads(statefile.read_text())
assert state['lap_owned'] and state['official_lap_retry']
(W/'tree-refinement-h7-before-pin-state.json').write_text(json.dumps(state, indent=2)+'\n')
state.update(head=head, source_tree=tree, base=base, repo=str(root),
    source_receipt=proof_file.name, release_active_prefix='tree-refinement-h7',
    integration_method=proof['integration_method'], stage='Final canonical source pinned; complete fresh release qualification required',
    current_head_ci_complete=False, native_ci_complete=False,
    current_head_local_preflight_complete=False, current_head_seasonal_review_complete=False,
    current_head_individually_inspected_images=0, current_head_required_native_checks=ordinary+every,
    native_runtime_checks_expected=ordinary+every, native_passed_parts=[],
    all_feature_head_release_qualifications_complete=False,
    release_head=head, current_dev_integration_required=False, preservation_complete=True,
    latest_dev_observed=live_dev, pending_integration_base=base,
    native_prefix='tree-refinement-h7-final-ci/native-merge',
    final_native_qualification='tree-refinement-h7-final-native-qualification.json',
    final_visual_qualification='tree-refinement-h7-final-visual-qualification.json',
    manual_visual_review='tree-refinement-h7-final-manual-visual-review.json',
    current_head_supplemental_visual_review='tree-refinement-h7-final-spring-fall-visual-review.json',
    release_ci_index='tree-refinement-h7-final-ci-index.json',
    release_visuals='tree-refinement-h7-current-visuals',
    current_head_release_dispatches='tree-refinement-h7-push-dispatch.json',
    stock_reports_retained=0, stock_reports_expected=15,
    current_native_status='Final canonical head pinned; fresh complete eight-part Native CI not yet qualified.',
    source_pinned_utc=proof['time_utc'],time_utc=proof['time_utc'])
statefile.write_text(json.dumps(state, indent=2)+'\n')
from tree_refinement_h7_source import load
load()
print(json.dumps({key: proof[key] for key in ('head','tree','base','runtime_steps','compiled_liberty_count','includes_1871_seasons_and_snow')}), flush=True)
