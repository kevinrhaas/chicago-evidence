#!/usr/bin/env python3
"""Prepare/dispatch one guarded canonical refresh; importing performs no action.

Use the companion control.mjs for ready/draft transitions through GitHub tools.
Every executable phase requires --execute. No application commit/checkout occurs.
"""
import argparse
import base64
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

from living_flora_endgame_common import W, R, A, REPOSITORY, git, git_env, load, own_lap_status, state
from living_flora_source import SOURCE, digest, iso

WORKFLOW = 'chicago-4d-pr-lap.yml'
SCHEMA = 'living-flora-canonical-handoff/v1'
PROTOCOL = ('.github/workflows/' + WORKFLOW, '.github/steward/pr-lap.sh')


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def narrow(row):
    return {key: row[key] for key in ('path', 'sha256')}


def scoped(value, *, exists=False):
    p = Path(value)
    p = (p if p.is_absolute() else W / p).resolve()
    assert p.is_relative_to(W), 'Control records must remain in the external task workspace'
    assert not p.is_relative_to(R), 'No application writes from canonical control'
    assert all(not (v / '.git').exists() for v in [p, *p.parents] if v != W), 'No evidence-repository writes'
    if exists:
        assert p.is_file(), str(p)
    return p


def atomic(path, value):
    path = scoped(path)
    temporary = path.with_name(path.name + f'.tmp-{os.getpid()}')
    with temporary.open('x') as f:
        json.dump(value, f, indent=2)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())
    os.replace(temporary, path)


class Context:
    def __init__(self, request):
        self.path = scoped(request, exists=True)
        self.q = json.loads(self.path.read_bytes())
        assert self.q['schema'] == SCHEMA and self.q['repository'] == REPOSITORY
        assert isinstance(self.q['pr'], int) and self.q['pr'] > 0
        assert re.fullmatch(r'[0-9a-f]{40}', self.q['from_head'])
        assert self.q['dispatch_body'] == {'ref': 'dev', 'inputs': {'only': str(self.q['pr'])}}
        self.folder = scoped(self.q['evidence_dir'])
        assert self.folder.is_dir() and not self.folder.is_symlink()

    def save(self):
        self.q['updated_utc'] = now()
        atomic(self.path, self.q)

    def retain(self, label, raw, suffix='.json', **metadata):
        assert re.fullmatch(r'[a-zA-Z0-9_.-]+', label)
        assert isinstance(raw, bytes)
        n = len(self.q['records']) + 1
        while True:
            path = self.folder / f'{n:05d}-{label}{suffix}'
            try:
                with path.open('xb') as f:
                    f.write(raw)
                    f.flush()
                    os.fsync(f.fileno())
                break
            except FileExistsError:
                n += 1
        row = {'path': str(path), 'sha256': hashlib.sha256(raw).hexdigest(),
               'bytes': len(raw), 'retained_utc': now(), 'label': label, **metadata}
        self.q['records'].append(row)
        self.save()
        return row

    def adopt(self, label, path, **metadata):
        path = scoped(path, exists=True)
        assert path.parent == self.folder and path.name.startswith('toolinput-')
        assert not any(row['path'] == str(path) for row in self.q['records']), 'Artifact already retained'
        row = {'path': str(path), 'sha256': digest(path), 'bytes': path.stat().st_size,
               'retained_utc': now(), 'label': label, **metadata}
        self.q['records'].append(row)
        self.save()
        return row

    def api(self, path, label):
        assert path and not path.startswith('/') and '..' not in path
        request = urllib.request.Request('https://api.github.com/repos/' + REPOSITORY + '/' + path,
                                         headers={'Accept': 'application/vnd.github+json', 'Cache-Control': 'no-cache'})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    raw, status = response.read(), response.status
                assert status == 200
                binding = self.retain(label, raw, method='GET', api_path=path, status=status)
                return json.loads(raw), binding
            except urllib.error.HTTPError as error:
                self.retain(label + '-http-error', error.read(), '.txt', method='GET',
                            api_path=path, status=error.code)
                if error.code not in (500, 502, 503, 504) or attempt == 2:
                    raise
                time.sleep(attempt + 1)

    def refs(self, label):
        names = ['refs/heads/dev', 'refs/heads/' + self.q['branch'],
                 f"refs/pull/{self.q['pr']}/head", self.q['lap_ref']]
        raw = git('ls-remote', 'origin', *names)
        binding = self.retain(label, (raw + '\n').encode(), '.txt', command=['git', 'ls-remote', 'origin', *names])
        rows = [line.split() for line in raw.splitlines()]
        assert all(len(row) == 2 and re.fullmatch(r'[0-9a-f]{40}', row[0]) for row in rows)
        assert len({row[1] for row in rows}) == len(rows)
        return {ref: oid for oid, ref in rows}, binding

    def pr(self, label):
        p, binding = self.api('pulls/' + str(self.q['pr']), label)
        assert p['number'] == self.q['pr']
        assert p['head']['ref'] == self.q['branch'] and p['base']['ref'] == 'dev'
        assert p['head']['repo']['full_name'] == p['base']['repo']['full_name'] == REPOSITORY
        return p, binding

    def runs(self, label):
        since = (iso(self.q['created_utc']) - dt.timedelta(minutes=5)).strftime('%Y-%m-%dT%H:%M:%SZ')
        all_rows, bindings = [], []
        for page in range(1, 21):
            query = urllib.parse.urlencode({'event': 'workflow_dispatch', 'per_page': 100,
                                             'page': page, 'created': '>=' + since})
            data, binding = self.api('actions/workflows/' + WORKFLOW + '/runs?' + query,
                                     f'{label}-page{page}')
            rows = data['workflow_runs']
            all_rows.extend(rows)
            bindings.append(binding)
            if len(rows) < 100:
                return all_rows, bindings
        raise AssertionError('Canonical run pagination is incomplete')


def open_pr(p):
    assert p['state'] == 'open' and not p['merged'], 'PR closed or merged during controlled handoff'
    assert not any(x['name'] == 'hold' for x in p['labels']), 'Do not bypass a hold label'
    assert p.get('auto_merge') is None, 'Disable any pre-armed auto-merge before this guarded handoff'


def conflicting(p):
    assert p['mergeable'] is False and p['mergeable_state'] == 'dirty', (
        'REFUSED: old head is not freshly mergeable:false/dirty. Keep it drafted and owned. '
        'Safer normal alternative: qualify the actual current Dev/head composition under the own lap, '
        'or prepare a separate reviewed integration branch; do not expose a mergeable old head to canonical/merge-ready.')


def guarded(ctx, *, draft):
    p = load()
    assert p['head'] == ctx.q['from_head'] and p['tree'] == ctx.q['from_tree']
    assert digest(SOURCE) == ctx.q['source_pin']['sha256']
    preflight_path = scoped(ctx.q['preflight']['path'], exists=True)
    assert digest(preflight_path) == ctx.q['preflight']['sha256']
    pf = json.loads(preflight_path.read_bytes())
    assert digest(scoped(pf['log'], exists=True)) == pf['log_sha256']
    saved, state_path = state(p)
    assert str(state_path) == ctx.q['state_path'] and saved['lap_owned']
    assert saved['lap_marker_oid'] == ctx.q['old_lap_oid']
    lease = own_lap_status(p, saved, require_live=True)
    pr, pr_binding = ctx.pr('guard-draft' if draft else 'guard-ready')
    open_pr(pr)
    assert pr['head']['sha'] == p['head'] and pr['draft'] is draft
    conflicting(pr)
    refs, ref_binding = ctx.refs('guard-remote-refs')
    assert refs['refs/heads/' + p['branch']] == refs[f"refs/pull/{p['pr']}/head"] == p['head']
    assert refs[ctx.q['lap_ref']] == ctx.q['old_lap_oid']
    ctx.q['last_guard'] = {'pr': pr_binding, 'refs': ref_binding, 'lease': lease, 'utc': now()}
    ctx.save()
    return p, saved, state_path, refs


def prepare(config_path):
    config = json.loads(scoped(config_path, exists=True).read_bytes())
    request_path = scoped(config['request'])
    assert not request_path.exists(), 'An existing intent must be observed/reconciled; never dispatch another attempt'
    p = load()
    saved, state_path = state(p)
    assert saved['lap_owned']
    preflight_path = scoped(config['preflight'], exists=True)
    pf = json.loads(preflight_path.read_bytes())
    assert pf['complete'] and pf['passed'] and pf['exit_code'] == 0 and pf['timed_out'] is False
    assert pf['head'] == p['head'] and pf.get('source_tree', pf.get('tree')) == p['tree']
    pf_log = scoped(pf['log'], exists=True)
    assert digest(pf_log) == pf['log_sha256']
    raw = re.sub(r'\x1b\[[0-9;]*m', '', pf_log.read_text(errors='replace'))
    assert re.search(r'^PREFLIGHT PASS\b', raw, re.M) and not re.search(r'^PREFLIGHT FAIL\b', raw, re.M)
    folder = scoped(config['evidence_dir'])
    folder.mkdir(exist_ok=False)
    value = {'schema': SCHEMA, 'repository': REPOSITORY, 'pr': p['pr'], 'branch': p['branch'],
             'from_head': p['head'], 'from_tree': p['tree'], 'manual_head': p['manual_head'],
             'manual_tree': p['manual_tree'], 'state_path': str(state_path),
             'source_pin': {'path': str(SOURCE), 'sha256': digest(SOURCE)},
             'preflight': {'path': str(preflight_path), 'sha256': digest(preflight_path)},
             'old_lap_oid': saved['lap_marker_oid'], 'lap_ref': saved['lap_marker_ref'],
             'owner': saved.get('owner', p.get('lap_owner')),
             'dispatch_body': {'ref': 'dev', 'inputs': {'only': str(p['pr'])}},
             'workflow': WORKFLOW, 'evidence_dir': str(folder), 'created_utc': now(),
             'post_attempted': False, 'accepted': False, 'records': [], 'head_observations': [],
             'scope': 'Canonical integration only; no final-source local Native, release or merge qualification claim'}
    assert isinstance(value['owner'], str) and value['owner'].strip()
    with request_path.open('x') as f:
        json.dump(value, f, indent=2)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())
    ctx = Context(request_path)
    _, _, _, refs = guarded(ctx, draft=True)
    runs, bindings = ctx.runs('pre-ready-runs')
    ctx.q.update(before_run_ids=sorted({r['id'] for r in runs}), before_run_records=bindings,
                 dev_at_prepare=refs['refs/heads/dev'])
    for name in (SOURCE, preflight_path, pf_log, state_path):
        ctx.retain('precondition-' + name.name, name.read_bytes(), name.suffix)
    _, marker_binding = ctx.api('git/commits/' + ctx.q['old_lap_oid'], 'old-owned-marker-commit')
    ctx.q['old_marker_record'] = marker_binding
    ctx.save()
    return {'request': str(request_path), 'ready_tool': {'repository_full_name': REPOSITORY, 'pr_number': p['pr']},
            'from_head': p['head'], 'old_lap_oid': ctx.q['old_lap_oid']}


def begin_ready(ctx):
    assert not ctx.q['post_attempted'] and not ctx.q.get('ready_attempted')
    guarded(ctx, draft=True)
    ctx.q.update(ready_attempted=True, ready_attempt_utc=now())
    ctx.save()
    return {'repository_full_name': REPOSITORY, 'pr_number': ctx.q['pr']}


def begin_draft(ctx):
    pr, binding = ctx.pr('immediate-pre-draft-pr')
    assert pr['state'] == 'open' and not pr['merged']
    ctx.q.setdefault('draft_attempts', []).append({'observed_head': pr['head']['sha'],
                                                  'already_draft': pr['draft'], 'pr_record': binding, 'utc': now()})
    ctx.save()
    return {'already_draft': pr['draft'], 'tool': {'repository_full_name': REPOSITORY, 'pr_number': ctx.q['pr']}}


def write_capture(ctx, path, text_json, append=False):
    path = scoped(path)
    assert path.parent == ctx.folder and path.name.startswith('toolinput-')
    assert not any(r['path'] == str(path) for r in ctx.q['records']), 'Never alter a retained artifact'
    data = json.loads(text_json)
    assert isinstance(data, str)
    with path.open('ab' if append else 'xb') as f:
        f.write(data.encode('utf-8'))
        f.flush()
        os.fsync(f.fileno())
    return {'path': str(path), 'bytes': path.stat().st_size}


def record_tool(ctx, kind, path):
    assert kind in ('ready', 'draft', 'job-log')
    p = scoped(path, exists=True)
    row = ctx.adopt('tool-' + kind, p)
    ctx.q.setdefault('tool_results', []).append({'kind': kind, **row})
    ctx.save()
    return row


def dispatch(ctx):
    assert ctx.q.get('ready_attempted') and not ctx.q['post_attempted']
    assert any(r['kind'] == 'ready' for r in ctx.q.get('tool_results', [])), 'Retain the actual ready tool result'
    p, saved, state_path, refs = guarded(ctx, draft=False)
    runs, bindings = ctx.runs('immediate-pre-dispatch-runs')
    # Retain exact protocol bytes for the requested Dev; a changed protocol needs review.
    ctx.q.update(before_run_ids=sorted({r['id'] for r in runs}), before_run_records=bindings,
                 dev_at_request=refs['refs/heads/dev'])
    for path in PROTOCOL:
        item, meta = ctx.api('contents/' + path + '?ref=' + refs['refs/heads/dev'],
                            'requested-protocol-' + Path(path).name)
        content = base64.b64decode(item['content'])
        assert item['encoding'] == 'base64' and item['path'] == path
        assert content == (R / path).read_bytes(), 'Canonical protocol changed; review before any release/POST'
        ctx.retain('requested-protocol-bytes-' + Path(path).name, content, '.txt', source_ref=refs['refs/heads/dev'], source_path=path)
    # A final read comes AFTER potentially slow metadata/source reads and BEFORE CAS release.
    guarded(ctx, draft=False)
    ctx.q.update(release_attempted=True, release_attempt_utc=now())
    ctx.save()
    command = ['git', 'push', '--porcelain', '--force-with-lease=' + ctx.q['lap_ref'] + ':' + ctx.q['old_lap_oid'],
               'origin', ':' + ctx.q['lap_ref']]
    result = subprocess.run(command, cwd=R, env=git_env, capture_output=True, timeout=120)
    ctx.retain('own-lap-exact-cas-release', result.stdout + result.stderr, '.log', command=command, exit_code=result.returncode)
    assert result.returncode == 0, 'CAS release uncertain/failed: reconcile and restore draft, never blindly repeat'
    remote, _ = ctx.refs('after-release-refs')
    assert ctx.q['lap_ref'] not in remote, 'Another lease exists after release; do not dispatch over it'
    assert remote['refs/heads/' + p['branch']] == p['head']
    ctx.q['own_marker_released'] = True
    saved.update(lap_owned=False, official_canonical_request=str(ctx.path),
                 stage='Canonical refresh requested; draft changed head immediately, then wait for canonical end before reacquiring')
    atomic(state_path, saved)
    ctx.q['state_after_release_sha256'] = digest(state_path)
    # Persist this irreversible boundary BEFORE the only workflow POST.
    ctx.q.update(post_attempted=True, post_attempt_utc=now())
    ctx.save()
    raw = json.dumps(ctx.q['dispatch_body'], separators=(',', ':')).encode()
    ctx.retain('workflow-dispatch-request-body', raw, method='POST', api_path='actions/workflows/' + WORKFLOW + '/dispatches')
    request = urllib.request.Request('https://api.github.com/repos/' + REPOSITORY + '/actions/workflows/' + WORKFLOW + '/dispatches',
                                     data=raw, method='POST', headers={'Accept': 'application/vnd.github+json', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            reply, status = response.read(), response.status
        ctx.retain('workflow-dispatch-response', reply, '.txt', method='POST', status=status)
        assert status == 204
        ctx.q.update(accepted=True, accepted_utc=now())
    except Exception as error:
        # Accepted-but-disconnected is possible. A watcher reconciles actual runs;
        # this persisted intent never authorizes a second POST.
        if isinstance(error, urllib.error.HTTPError):
            ctx.retain('workflow-dispatch-http-error', error.read(), '.txt', status=error.code)
        ctx.q.update(post_outcome_uncertain=True, post_error_type=type(error).__name__, post_error=str(error))
    ctx.save()
    return {'request': str(ctx.path), 'post_attempted': True, 'accepted': ctx.q['accepted'],
            'post_outcome_uncertain': ctx.q.get('post_outcome_uncertain', False), 'next': 'observe only; never dispatch this intent again'}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('command', choices=('prepare', 'begin-ready', 'begin-draft', 'record-tool', 'dispatch', 'write-capture'))
    ap.add_argument('--execute', action='store_true')
    ap.add_argument('--config')
    ap.add_argument('--request')
    ap.add_argument('--kind')
    ap.add_argument('--file')
    ap.add_argument('--text-json')
    ap.add_argument('--append', action='store_true')
    args = ap.parse_args()
    assert args.execute, 'Prepared only; explicit --execute is required'
    if args.command == 'prepare':
        result = prepare(args.config)
    else:
        ctx = Context(args.request)
        result = (begin_ready(ctx) if args.command == 'begin-ready' else
                  begin_draft(ctx) if args.command == 'begin-draft' else
                  write_capture(ctx, args.file, args.text_json, args.append) if args.command == 'write-capture' else
                  record_tool(ctx, args.kind, args.file) if args.command == 'record-tool' else dispatch(ctx))
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
