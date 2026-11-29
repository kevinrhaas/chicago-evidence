#!/usr/bin/env python3
"""Observe/reconcile one persisted canonical intent; importing performs no action."""
import argparse
import base64
import datetime as dt
import json
import re
import subprocess
from pathlib import Path

from living_flora_canonical_handoff import Context, PROTOCOL, WORKFLOW, atomic, narrow, now, open_pr, scoped
from living_flora_endgame_common import R, A, REPOSITORY, git, git_env, own_lap_status
from living_flora_source import digest, iso


def observe(ctx):
    q = ctx.q
    pr, pr_binding = ctx.pr('watch-pr')
    head = pr['head']['sha']
    observation = {'head': head, 'draft': pr['draft'], 'state': pr['state'], 'merged': pr['merged'],
                   'mergeable': pr['mergeable'], 'mergeable_state': pr['mergeable_state'],
                   'pr_record': pr_binding, 'utc': now()}
    q['head_observations'].append(observation)
    ctx.save()
    if pr['merged'] or pr['state'] != 'open':
        return {'action': 'stop', 'reason': 'Unexpected merged/closed PR; retain actual state and inspect', **observation}
    # Protect first, before run/log discovery: a pushed head must be drafted promptly.
    old_still_dirty = head == q['from_head'] and pr['mergeable'] is False and pr['mergeable_state'] == 'dirty'
    if not pr['draft'] and (head != q['from_head'] or not old_still_dirty or not q.get('post_attempted')):
        q['draft_required'] = True
        ctx.save()
        return {'action': 'restore_draft', 'tool': {'repository_full_name': REPOSITORY, 'pr_number': q['pr']}, **observation}
    # Only after the protective draft decision do slower ref/run/log reads.
    refs, refs_binding = ctx.refs('watch-refs')
    observation['refs_record'] = refs_binding
    ctx.save()
    if not (refs.get('refs/heads/' + q['branch']) == refs.get(f"refs/pull/{q['pr']}/head") == head):
        return {'action': 'restore_draft' if not pr['draft'] else 'wait',
                'tool': {'repository_full_name': REPOSITORY, 'pr_number': q['pr']},
                'reason': 'PR/remote head observations are not yet coherent; protect before any binding', **observation}
    if head != q['from_head']:
        q.update(observed_new_head=head, draft_restored_after_push=pr['draft'])
        ctx.save()
    if not q.get('post_attempted'):
        return {'action': 'stop', 'reason': 'No workflow POST was attempted; draft/own lease retained or must be reconciled', **observation}
    rows, pages = ctx.runs('watch-run-list')
    posted = iso(q['post_attempt_utc'])
    earliest = dt.datetime.fromtimestamp(int(posted.timestamp()), dt.timezone.utc)
    candidates = [r for r in rows if r['id'] not in q['before_run_ids'] and r['head_branch'] == 'dev'
                  and r['event'] == 'workflow_dispatch' and iso(r['created_at']) >= earliest
                  and r['path'] == '.github/workflows/' + WORKFLOW]
    if not q.get('run_scope_proven'):
        if len(candidates) != 1:
            q.update(run_reconciliation_candidates=[r['id'] for r in candidates], run_reconciliation_pages=pages)
            ctx.save()
            return {'action': 'wait' if not candidates else 'reconcile',
                    'reason': 'Await one actual new run; ambiguous dispatches are never guessed or repeated',
                    'candidates': q['run_reconciliation_candidates'], **observation}
        selected = candidates[0]
        # Timing alone discovers a candidate, never our scoped workflow. Its
        # completed ORIGINAL job log must prove LAP_ONLY and the actual PR header.
        prior = q.get('candidate_run_id')
        assert prior is None or prior == selected['id'], 'Candidate changed: reconcile, never guess'
        q.update(candidate_run_id=selected['id'], candidate_run_url=selected['html_url'],
                 candidate_workflow_checkout=selected['head_sha'], candidate_run_attempt=selected['run_attempt'],
                 actual_run_reconciled=False)
        ctx.save()
    selected_id = q.get('run_id', q.get('candidate_run_id'))
    checkout = q.get('workflow_checkout', q.get('candidate_workflow_checkout'))
    attempt = q.get('run_attempt', q.get('candidate_run_attempt'))
    run, run_binding = ctx.api('actions/runs/' + str(selected_id), 'watch-selected-run')
    assert run['id'] == selected_id and run['event'] == 'workflow_dispatch' and run['head_branch'] == 'dev'
    assert run['path'] == '.github/workflows/' + WORKFLOW and run['head_sha'] == checkout
    assert run['run_attempt'] == attempt, 'Actual workflow was rerun; reconcile attempts rather than mixing them'
    jobs, job_bindings = [], []
    for page in range(1, 21):
        batch, binding = ctx.api(f"actions/runs/{selected_id}/jobs?per_page=100&page={page}", f'watch-jobs-page{page}')
        assert all(j['run_id'] == run['id'] and j['head_sha'] == run['head_sha'] for j in batch['jobs'])
        jobs.extend(batch['jobs'])
        job_bindings.append(binding)
        if len(batch['jobs']) < 100:
            break
    else:
        raise AssertionError('Job pagination incomplete')
    q.update(latest_run=narrow(run_binding), latest_jobs=list(map(narrow, job_bindings)), canonical_status=run['status'],
             canonical_conclusion=run['conclusion'], canonical_jobs=[{k: j.get(k) for k in ('id', 'name', 'status', 'conclusion', 'head_sha')} for j in jobs])
    if not q.get('protocol_sources'):
        retained = {}
        for path in PROTOCOL:
            item, _ = ctx.api('contents/' + path + '?ref=' + run['head_sha'], 'actual-protocol-' + Path(path).name)
            assert item['encoding'] == 'base64' and item['path'] == path
            row = ctx.retain('actual-protocol-bytes-' + Path(path).name, base64.b64decode(item['content']), '.txt',
                             source_ref=run['head_sha'], source_path=path)
            retained[path] = {'ref': run['head_sha'], 'sha256': row['sha256'], 'retained': narrow(row)}
        q['protocol_sources'] = retained
    ctx.save()
    need_logs = [j['id'] for j in jobs if j['status'] == 'completed' and str(j['id']) not in q.get('job_logs', {})]
    if run['status'] != 'completed':
        return {'action': 'wait', 'run_id': run['id'], 'run_status': run['status'], **observation}
    assert all(j['status'] == 'completed' for j in jobs)
    if not q.get('run_scope_proven'):
        if need_logs:
            return {'action': 'retain_job_logs', 'job_ids': need_logs, 'candidate_run_id': selected_id,
                    'scope_not_yet_proven': True, **observation}
        assert len(jobs) == 1 and jobs[0]['name'] == 'lap', 'Unexpected canonical workflow job protocol'
        witness = q['job_logs'][str(jobs[0]['id'])]
        log_path = scoped(witness['job_log']['path'], exists=True)
        assert digest(log_path) == witness['job_log']['sha256']
        raw = log_path.read_text(errors='strict')
        lines = [re.sub(r'^\d{4}-\d\d-\d\dT[0-9:.]+Z ', '', line) for line in raw.splitlines()]
        groups = [i for i, line in enumerate(lines) if line == '##[group]Run bash .github/steward/pr-lap.sh']
        assert len(groups) == 1, 'Original canonical command group is missing/ambiguous'
        start = groups[0]
        end = next(i for i in range(start + 1, len(lines)) if lines[i] == '##[endgroup]')
        lap_only = [m[1] for line in lines[start:end] if (m := re.fullmatch(r'\s*LAP_ONLY: (\d+)', line))]
        headers = [m.groups() for line in lines[end:] if (m := re.fullmatch(r'=== PR #(\d+)\s+\(([^)]+)\)', line))]
        if lap_only != [str(q['pr'])] or headers != [(str(q['pr']), q['branch'])]:
            q.update(scope_reconciliation_required=True, selected_run_scope={'lap_only': lap_only, 'pr_headers': headers})
            ctx.save()
            return {'action': 'reconcile', 'reason': 'Candidate job log is not uniquely scoped to this actual PR/branch',
                    'candidate_run_id': selected_id, 'lap_only': lap_only, 'pr_headers': headers, **observation}
        q.update(run_id=selected_id, run_url=q['candidate_run_url'], workflow_checkout=checkout, run_attempt=attempt,
                 run_scope_proven=True, actual_run_reconciled=True, accepted_observed_by_scoped_run=True,
                 accepted_observed_by_run=True,
                 run_scope_proof={'lap_only': str(q['pr']), 'pr_header': list(headers[0]),
                                  'job_record': witness['job_record'], 'job_log': witness['job_log'],
                                  'command_group': 'Run bash .github/steward/pr-lap.sh'})
        ctx.save()
    if not pr['draft']:
        return {'action': 'restore_draft', 'tool': {'repository_full_name': REPOSITORY, 'pr_number': q['pr']}, **observation}
    if q.get('control_complete'):
        assert refs.get(q['lap_ref']) == q['new_owned_lap']['oid'], 'Reclaimed own marker changed'
        if need_logs:
            return {'action': 'retain_job_logs', 'job_ids': need_logs, 'run_id': run['id'], **observation}
        return {'action': 'complete', 'control_complete': True, 'outcome': q['outcome'],
                'canonical_refresh_claimed': False, **observation}
    if q['lap_ref'] in refs:
        # No marker deletion or stale/live holder takeover from a watcher.
        return {'action': 'wait', 'reason': 'A lap marker remains; never steal it', 'marker_oid': refs[q['lap_ref']], **observation}
    return {'action': 'reacquire', 'run_id': run['id'], 'run_conclusion': run['conclusion'],
            'head_changed': head != q['from_head'], **observation}


def retain_log(ctx, job_id, path, tool_path):
    selected_id = ctx.q.get('run_id', ctx.q.get('candidate_run_id'))
    checkout = ctx.q.get('workflow_checkout', ctx.q.get('candidate_workflow_checkout'))
    assert selected_id
    job, metadata = ctx.api('actions/jobs/' + str(job_id), 'retained-job-record')
    assert job['id'] == job_id and job['run_id'] == selected_id
    assert job['head_sha'] == checkout and job['status'] == 'completed'
    assert str(job_id) not in ctx.q.get('job_logs', {}), 'Do not overwrite an original job log'
    file = scoped(path, exists=True)
    tool = scoped(tool_path, exists=True)
    row = ctx.adopt('job-' + str(job_id), file, job_id=job_id, run_id=job['run_id'])
    original_tool = ctx.adopt('job-' + str(job_id) + '-tool-result', tool)
    ctx.q.setdefault('job_logs', {})[str(job_id)] = {'job_record': narrow(metadata), 'job_log': narrow(row), 'tool_result': narrow(original_tool)}
    ctx.save()
    return ctx.q['job_logs'][str(job_id)]


def reacquire(ctx):
    status = observe(ctx)
    assert status['action'] == 'reacquire', 'Canonical workflow must end, PR be draft and marker absent'
    q = ctx.q
    assert q['run_scope_proven'] and q['actual_run_reconciled']
    path = scoped(q['state_path'], exists=True)
    assert digest(path) == q['state_after_release_sha256'], 'External state changed; reconcile before overwriting'
    saved = json.loads(path.read_bytes())
    assert not saved['lap_owned'] and saved['official_canonical_request'] == str(ctx.path)
    # Check again immediately before the normal, non-force acquisition.
    pr, _ = ctx.pr('pre-acquire-pr')
    open_pr(pr)
    assert pr['draft'] and pr['head']['sha'] == status['head']
    refs, _ = ctx.refs('pre-acquire-refs')
    assert q['lap_ref'] not in refs and refs['refs/heads/' + q['branch']] == pr['head']['sha']
    q.update(reacquire_attempted=True, reacquire_started_utc=now())
    ctx.save()
    command = ['node', 'tools/ticket.mjs', 'lap', str(q['pr']), '--by', q['owner']]
    env = dict(git_env)
    env['PATH'] = '/workspace/work/node22/bin:' + env['PATH']
    result = subprocess.run(command, cwd=A, env=env, capture_output=True, timeout=120)
    ctx.retain('new-own-lap-take', result.stdout + result.stderr, '.log', command=command, exit_code=result.returncode)
    assert result.returncode == 0, 'Acquisition failed; never force or steal another holder'
    refs, _ = ctx.refs('after-acquire-refs')
    marker = refs.get(q['lap_ref'])
    assert marker and marker != q['old_lap_oid']
    check = subprocess.run(['node', 'tools/ticket.mjs', 'lap', str(q['pr']), '--status'],
                           cwd=A, env=env, capture_output=True, timeout=120)
    ctx.retain('new-own-lap-status', check.stdout + check.stderr, '.log', exit_code=check.returncode)
    assert check.returncode == 3 and q['owner'] in check.stdout.decode()
    saved.update(head=pr['head']['sha'], lap_owned=True, lap_marker_oid=marker,
                 lap_status=check.stdout.decode(), manual_head=q['manual_head'],
                 stage='Canonical run ended; actual current head drafted and own lap held; canonical proof and fresh final qualification required')
    lease = own_lap_status({'pr': q['pr'], 'head': q['from_head']}, saved, require_live=True)
    started = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=lease['age_hours'], seconds=5)
    saved.update(lap_marker_ref=q['lap_ref'], lap_started_utc_conservative=started.isoformat(),
                 lap_expire_utc_conservative=(started + dt.timedelta(hours=lease['run_hours_limit_from_committed_ticket_tool'])).isoformat(),
                 lap_renew_by_utc=(started + dt.timedelta(hours=lease['run_hours_limit_from_committed_ticket_tool'], minutes=-40)).isoformat())
    again, _ = ctx.pr('after-acquire-pr')
    assert again['draft'] and again['head']['sha'] == pr['head']['sha'] and not again['merged']
    atomic(path, saved)
    q.update(new_owned_lap=lease, reclaimed_head=pr['head']['sha'], draft_restored_after_push=pr['draft'],
             control_complete=True, canonical_refresh_claimed=False,
             outcome='head_changed_reclaimed' if pr['head']['sha'] != q['from_head'] else 'completed_without_head_change_reclaimed')
    ctx.save()
    return {'control_complete': True, 'head': pr['head']['sha'], 'draft': True, 'new_owned_lap': marker,
            'outcome': q['outcome'], 'final_qualification_claimed': False}


def finalize(ctx, snapshot):
    result = observe(ctx)
    q = ctx.q
    assert result['action'] == 'complete' and q['control_complete']
    assert q['outcome'] == 'head_changed_reclaimed', 'No-head-change completion is not canonical refresh evidence'
    assert q['run_scope_proven'] and q['actual_run_reconciled']
    assert q['canonical_status'] == 'completed' and q['canonical_jobs']
    assert all(j['status'] == 'completed' and str(j['id']) in q['job_logs'] for j in q['canonical_jobs'])
    state_path = scoped(q['state_path'], exists=True)
    saved = json.loads(state_path.read_bytes())
    assert saved['head'] == result['head'] and saved['lap_owned']
    assert saved['lap_marker_oid'] == q['new_owned_lap']['oid']
    lease = own_lap_status({'pr': q['pr'], 'head': q['from_head']}, saved, require_live=True)
    actual, binding = ctx.api('git/commits/' + result['head'], 'actual-reclaimed-head-commit')
    assert actual['sha'] == result['head'] and re.fullmatch(r'[0-9a-f]{40}', actual['tree']['sha'])
    q.update(reclaimed_tree=actual['tree']['sha'], reclaimed_commit_record=binding,
             final_owned_lap=lease, artifact_retention_complete=True, completed_control_utc=now())
    ctx.save()
    for row in q['records']:
        path = scoped(row['path'], exists=True)
        assert path.stat().st_size == row['bytes'] and digest(path) == row['sha256'], 'Retained control artifact changed'
    path = scoped(snapshot)
    assert not path.exists() and path != ctx.path, 'Completed control snapshot must be a new immutable file'
    with path.open('x') as f:
        json.dump(q, f, indent=2)
        f.write('\n')
        f.flush()
        import os
        os.fsync(f.fileno())
    # The immutable snapshot is the certificate input; the live request can
    # receive later notes without changing that completed-control proof.
    return {'complete': True, 'control_snapshot': {'path': str(path), 'sha256': digest(path)},
            'head': q['reclaimed_head'], 'tree': q['reclaimed_tree'],
            'canonical_refresh_claimed': False, 'final_ci_or_local_native_claimed': False}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('command', choices=('observe', 'retain-log', 'reacquire', 'finalize'))
    ap.add_argument('--execute', action='store_true')
    ap.add_argument('--request', required=True)
    ap.add_argument('--job-id', type=int)
    ap.add_argument('--file')
    ap.add_argument('--tool-file')
    ap.add_argument('--snapshot')
    args = ap.parse_args()
    assert args.execute, 'Prepared only; explicit --execute is required'
    ctx = Context(args.request)
    result = (observe(ctx) if args.command == 'observe' else reacquire(ctx) if args.command == 'reacquire'
              else finalize(ctx, args.snapshot) if args.command == 'finalize'
              else retain_log(ctx, args.job_id, args.file, args.tool_file))
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
