"""Prepare a fresh expected-head Dev squash request; this script never merges."""
import datetime
import json
import os
import re
import subprocess
import time
from pathlib import Path
from living_flora_endgame_common import (
    W, R, A, PREFIX, REPOSITORY, api, all_reviews, canonical_ticket, digest,
    ensure_object, git, git_env, iso, live_refs, load, own_lap_status, receipt, state, visual_file, work_file,
)
from vegetation_exact_note_folds import verify_folds
from vegetation_pr_final_grid import qualify as grid
from vegetation_stock_frame_budget_audit import qualify as audit
from living_flora_reported_shrub_guard import verify_reported_shrubs

p = load()
checks = {}
qualifications = {}
for kind in ('native', 'smoke', 'stock-grid', 'visual', 'auxiliary'):
    q, binding = receipt(f'{PREFIX}-final-{kind}-qualification.json', p)
    qualifications[kind] = q
    checks[kind] = binding
native = qualifications['native']
assert native['all8_stock_native_parts_complete'] and native['unique_runtime_steps'] == p['runtime_steps']
assert native['declared_steps'] == p['declared_steps'] and native['every_part_steps'] == p['every_part_steps']
for row in native['parts']:
    assert digest(work_file(row['log'])) == row['log_sha256']
smoke = qualifications['smoke']
assert smoke['all15_sections_exactly_once_at_both_viewports'] and smoke['failed_assertions'] == 0
assert len(smoke['reports']) == 8 and smoke['passed_assertions'] > 0
for row in smoke['reports']:
    assert digest(work_file(row['log'])) == row['log_sha256']
stock = qualifications['stock-grid']
assert stock['stock_reports'] == grid(PREFIX)
assert stock['original_frame_policy'] == audit(PREFIX)
assert stock['stock_reports']['expected_reports'] == len(stock['stock_reports']['reports']) == 15
for row in stock['original_job_log_bindings']:
    path = W/(PREFIX+'-final-ci/jobs/standard_grid')/str(row['job_id'])/'job.log'
    assert digest(path) == row['log_sha256']

visual = qualifications['visual']
coverage = visual['coverage']
assert visual['all_images_actually_viewed'] and visual['viewed_image_count'] == len(visual['images']) > 0
assert len(coverage['expected_case_ids']) == len(coverage['completed_case_ids']) == len(visual['cases']) == 8
assert len(set(coverage['expected_case_ids'])) == 8 and set(coverage['expected_case_ids']) == set(coverage['completed_case_ids'])
assert {case['id'] for case in visual['cases']} == set(coverage['completed_case_ids'])
assert coverage['all_years_both_viewports_all4seasons_all3tiers']
assert set(map(int, coverage['years'])) == {1812, 1835, 1871, 1904}
assert set(coverage['viewports']) == {'desktop', 'mobile'}
assert set(coverage['seasons']) == {'spring', 'summer', 'fall', 'winter'}
assert set(coverage['tiers']) == {'full', 'balanced', 'light'}
assert coverage['real_vine_views'] and coverage['evergreen_1904_views']
assert coverage['sheltered_conservatory_views']
assert coverage['k13_source_proofs_verified']
assert coverage['camera_revalidation_chain_verified']
assert set(coverage['fire_conditions']) == {'before', 'catching', 'burnt', 'rewound', 'reset'}
assert coverage['program_and_lod_quiet_verified'] and coverage['zero_real_errors']
assert len({str(visual_file(row['path'])) for row in visual['images']}) == len(visual['images'])
for field in ('source_proof', 'snapshot_receipt', 'input_index'):
    row = visual[field]
    assert digest(work_file(row['path'])) == row['sha256'], field
for case in visual['cases']:
    parts = case.get('parts', [case])
    assert parts, case['id']
    for part in parts:
        for prefix in ('report', 'invocation', 'log'):
            assert digest(visual_file(part[prefix+'_path'])) == part[prefix+'_sha256'], case['id']
        if 'helper_path' in part:
            assert digest(work_file(part['helper_path'])) == part['helper_sha256'], case['id']
        assert digest(work_file(part['driver_path'])) == part['driver_sha256'], case['id']
for row in visual['images']:
    assert digest(visual_file(row['path'])) == row['sha256']
for row in visual['view_ledgers']:
    assert digest(work_file(row['path'])) == row['sha256']
for row in visual['camera_source_proofs']:
    assert digest(work_file(row['path'])) == row['sha256']
assert visual['camera_proof_dependencies'], 'Source camera revalidation dependencies must remain bound'
for row in visual['camera_proof_dependencies']:
    assert digest(work_file(row['path'])) == row['sha256']

reported_shrubs = verify_reported_shrubs(p)
checks['reported-shrubs'] = reported_shrubs['receipt']

preflight, checks['preflight'] = receipt(p.get('preflight_receipt', PREFIX+'-final-preflight-part2of32.json'),
                                       p, complete=False)
assert preflight['kind'] == 'preflight' and preflight['passed'] and preflight['exit_code'] == 0 and not preflight['timed_out']
log = work_file(preflight['log'])
assert digest(log) == preflight['log_sha256']
text = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text(errors='replace'))
assert re.search(r'^PREFLIGHT PASS\b', text, re.M) and not re.search(r'^PREFLIGHT FAIL\b', text, re.M)
index, checks['ci_index'] = receipt(PREFIX+'-final-ci-index.json', p, complete=False, source=False)
assert index['head'] == p['head'] and index['tree'] == p['tree'] and index['pr'] == p['pr']
assert not index['missing_required_automatic'] and not index.get('unaccounted_dispatch_runs')
fresh_runs = {}
for name, expected in index['runs'].items():
    run = api('actions/runs/'+str(expected['id']))
    for field in ('id', 'head_sha', 'head_branch', 'path', 'event', 'run_attempt'):
        assert run[field] == expected[field], (name, field)
    assert run['head_sha'] == p['head'] and run['head_branch'] == p['branch']
    assert run['status'] == 'completed' and run['conclusion'] == 'success', name
    fresh_runs[name] = {key: run[key] for key in ('id', 'head_sha', 'head_branch', 'path', 'event', 'run_attempt', 'status', 'conclusion')}
assert all(row['status'] == 'completed' and row['conclusion'] in ('cancelled', 'success')
           for row in index.get('retired_dispatch_runs', []))

threads, checks['review_threads'] = receipt(p.get('review_threads_receipt', PREFIX+'-final-premerge-threads.json'),
                                          p, source=False)
assert threads['head'] == p['head'] and threads['pr'] == p['pr']
assert all(row.get('isResolved') is True or row.get('is_resolved') is True for row in threads['review_threads'])
now = datetime.datetime.now(datetime.timezone.utc)
age = (now-iso(threads['captured_utc'])).total_seconds()
assert -30 <= age <= 600, 'Capture fresh current-head review threads before the final guard'
reviews = all_reviews(p['pr'])
effective = {}
for review in sorted(reviews, key=lambda row: (row.get('submitted_at') or '', row['id'])):
    if review['state'] in ('APPROVED', 'CHANGES_REQUESTED', 'DISMISSED'):
        effective[review['user']['login']] = review['state']
assert 'CHANGES_REQUESTED' not in effective.values(), effective
(W/(PREFIX+'-final-premerge-reviews.json')).write_text(json.dumps(reviews, indent=2)+'\n')

s, state_path = state(p)
assert s['lap_owned']
T = A/'tickets'
assert T.is_dir() and not T.is_symlink() and T.resolve().is_relative_to(R)
ticket_bindings = [canonical_ticket(T, ticket, 'review', p['pr']) for ticket in s['tickets']]
refs = live_refs(p, s['lap_marker_ref'])
assert refs[f"refs/pull/{p['pr']}/head"] == p['head']
assert refs[s['lap_marker_ref']] == s['lap_marker_oid'], 'Own lap changed; never act on a different lease'
lap_status = own_lap_status(p, s, require_live=True)
merge_ref = refs[f"refs/pull/{p['pr']}/merge"]
for sha in {refs['refs/heads/dev'], merge_ref}:
    ensure_object(sha)
parents = git('show', '-s', '--format=%P', merge_ref).split()
assert parents == [refs['refs/heads/dev'], p['head']], 'GitHub merge ref is stale relative to live Dev/head'
tree = git('rev-parse', merge_ref+'^{tree}')
folds = verify_folds(R, native['actual_checkout_tree'], tree)
for attempt in range(3):
    pr = api('pulls/'+str(p['pr']))
    if pr['mergeable'] is not None:
        break
    time.sleep(2)
assert pr['state'] == 'open' and not pr['draft'] and not pr['merged'] and pr['head']['sha'] == p['head']
assert pr['base']['ref'] == 'dev' and pr['head']['repo']['full_name'] == pr['base']['repo']['full_name'] == REPOSITORY
assert pr['mergeable'] is True and pr['mergeable_state'] == 'clean' and not any(label['name'] == 'hold' for label in pr['labels'])
assert live_refs(p, s['lap_marker_ref']) == refs, 'Live refs moved during final guard; read again before merging'
load()
request = {'repository_full_name': REPOSITORY, 'pr_number': p['pr'],
           'expected_head_sha': p['head'], 'merge_method': 'squash'}
out = {'complete': True, 'pr': p['pr'], 'head': p['head'], 'source_tree': p['tree'],
       'dev': refs['refs/heads/dev'], 'actual_green_ci_merge': native['actual_checkout'],
       'actual_green_ci_tree': native['actual_checkout_tree'], 'github_merge_ref_at_guard': merge_ref,
       'github_merge_ref_parents': parents, 'qualified_composition_tree': tree,
       'only_exact_official_folds': folds, 'qualifications': checks, 'fresh_runs': fresh_runs,
       'canonical_ticket_bindings': ticket_bindings,
       'owned_lap': lap_status,
       'state_sha256': digest(state_path), 'pr_mergeable_state': pr['mergeable_state'],
       'complete_native_before_manual_commit': True, 'merge_request': request,
       'scope': 'Expected-head squash into Dev only. The guard emits a request and never calls merge or production deployment.',
       'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/(PREFIX+'-final-merge-guard.json')).write_text(json.dumps(out, indent=2)+'\n')
(W/(PREFIX+'-final-merge-request.json')).write_text(json.dumps(request, indent=2)+'\n')
print(json.dumps({key: out[key] for key in ('complete', 'pr', 'head', 'dev', 'qualified_composition_tree', 'merge_request', 'time_utc')}))
