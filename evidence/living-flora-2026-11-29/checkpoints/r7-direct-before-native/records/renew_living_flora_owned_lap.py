#!/usr/bin/env python3
"""Renew only this session's exact PR2500 lap; imports perform no actions.

renew makes at most one exact-lease push per old OID. reconcile only observes an
already recorded attempt. Neither verb changes HEAD/index/app/source-pin bytes.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

W = Path('/workspace/work')
R = W/'living-flora'
SOURCE = W/'living-flora-final-source.json'
STATE = W/'living-flora-state.json'
TICKET = R/'chicago/4d/tools/ticket.mjs'
READER = W/'vegetation_github_api_read.py'
TICKET_SHA = 'ae19817ade6eec853bf5dd40762a2064fffdb86f4b0ac8837b212419ae9ceb6c'
READER_SHA = '12d1759c42bb6e61d84f958dc285eaf6563471a7efbf61ab19fb522fd3a1d151'
PR = 2500
BRANCH = 'steward/t3866-living-flora'
OWNER = 'Living flora session'
REF = 'refs/heads/lap/pr-2500'
EMPTY_TREE = '4b825dc642cb6eb9a060e54bf8d69288fbee4904'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True)+'\n').encode()


def now():
    return dt.datetime.now(dt.timezone.utc)


def binding(path):
    return {'path': str(path), 'sha256': sha(Path(path).read_bytes())}


def put(path, data):
    with Path(path).open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    return binding(path)


def environment():
    env = dict(os.environ)
    for key in ('GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR'):
        env.pop(key, None)
    env.update(GIT_NO_LAZY_FETCH='1', GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0',
               PYTHONDONTWRITEBYTECODE='1')
    return env


def git(*args):
    return subprocess.check_output(['git', '--no-optional-locks', *args],
                                   cwd=R, env=environment(), timeout=30)


def local_snapshot():
    index = Path(git('rev-parse', '--git-path', 'index').decode().strip())
    if not index.is_absolute():
        index = R/index
    return {'head': git('rev-parse', 'HEAD').decode().strip(),
            'index_sha256': sha(index.read_bytes()),
            'status_sha256': sha(git('status', '--porcelain=v1', '-z', '--untracked-files=all')),
            'diff_sha256': sha(git('diff', '--no-ext-diff', '--binary', 'HEAD'))}


def marker(oid):
    assert re.fullmatch('[0-9a-f]{40}', oid)
    raw = git('cat-file', 'commit', oid)
    headers, message = raw.decode().split('\n\n', 1)
    assert headers.splitlines()[0] == 'tree '+EMPTY_TREE
    assert not any(line.startswith('parent ') for line in headers.splitlines())
    stamp = int(git('show', '-s', '--format=%ct', oid).decode())
    first = message.strip().splitlines()[0]
    assert re.fullmatch(r'lap PR #2500 — Living flora session \d{1,2}/\d{1,2}/\d{4}, '
                        r'\d{1,2}:\d{2}:\d{2} [AP]M CT', first), 'Marker is not our exact dated holder'
    assert len(re.findall(r'^nonce: [a-z0-9]+$', message, re.M)) == 1
    display = ' | '.join(line for line in message.strip().splitlines() if not line.startswith('nonce: '))
    return {'oid': oid, 'timestamp': stamp, 'message': message, 'display': display,
            'commit_sha256': sha(raw), 'tree': EMPTY_TREE, 'parents': []}


def expected_state(before, new, receipt_path):
    start = dt.datetime.fromtimestamp(new['timestamp'], dt.timezone.utc)
    return {**before, 'lap_owned': True, 'lap_marker_oid': new['oid'],
            'lap_status': 'held lap/pr-2500 — taken 1m ago — '+new['display']+'\n',
            'lap_started_utc_conservative': start.isoformat(),
            'lap_expire_utc_conservative': (start+dt.timedelta(hours=3)).isoformat(),
            'lap_renew_by_utc': (start+dt.timedelta(hours=2, minutes=20)).isoformat(),
            'lap_renewal_receipt': str(receipt_path)}


def observe(folder, intent, expected_oid, label, *, allow_updated=False):
    assert binding(SOURCE) == intent['source_pin']
    assert sha(TICKET.read_bytes()) == TICKET_SHA and sha(READER.read_bytes()) == READER_SHA
    assert binding(Path(__file__).resolve()) == intent['helper']
    for row in intent['retained_inputs'].values():
        assert binding(Path(row['path'])) == row
    assert local_snapshot() == intent['local_snapshot'], 'Local app/index/HEAD changed'
    saved = json.loads((folder/'state-before.json').read_bytes())
    state_bytes = STATE.read_bytes()
    allowed = [(folder/'state-before.json').read_bytes()]
    if allow_updated:
        allowed.append(encoded(expected_state(saved, intent['new_marker'], folder/'renewal-receipt.json')))
    assert state_bytes in allowed, 'Release state changed; reconcile manually'
    source = json.loads(SOURCE.read_bytes())
    assert source['pr'] == saved['pr'] == PR and source['head'] == saved['head']
    assert source['tree'] == saved['tree'] == git('rev-parse', saved['head']+'^{tree}').decode().strip()
    assert source['branch'] == saved['branch'] == BRANCH and source['release_state'] == STATE.name
    assert source['lap_owner'] == saved['owner'] == OWNER and saved['lap_owned'] is True
    assert saved['lap_marker_ref'] == REF and saved['lap_marker_oid'] == intent['old_marker']['oid']
    assert intent['old_marker']['display'].split(' — ')[-1] == saved['lap_status'].strip().split(' — ')[-1]
    if expected_oid == intent['old_marker']['oid']:
        assert 0 <= now().timestamp()-intent['old_marker']['timestamp'] < 3*3600
    from vegetation_github_api_read import read
    pr = read('repos/kevinrhaas/chicago/pulls/2500')
    put(folder/(label+'-pr.json'), encoded(pr))
    assert pr['number'] == PR and pr['state'] == 'open' and pr['draft'] is True
    assert not pr.get('merged') and pr.get('auto_merge') is None
    assert pr['head']['sha'] == saved['head'] and pr['head']['ref'] == BRANCH
    assert pr['head']['repo']['full_name'] == pr['base']['repo']['full_name'] == 'kevinrhaas/chicago'
    assert pr['base']['ref'] == 'dev'
    raw = git('ls-remote', 'origin', 'refs/heads/'+BRANCH, 'refs/pull/2500/head', REF)
    put(folder/(label+'-refs.txt'), raw)
    pairs = [line.split() for line in raw.decode().splitlines()]
    assert all(len(row) == 2 for row in pairs) and len(pairs) == 3
    refs = {name: oid for oid, name in pairs}
    assert refs['refs/heads/'+BRANCH] == refs['refs/pull/2500/head'] == saved['head']
    assert refs[REF] == expected_oid, 'Exact marker changed; never retry or steal'
    assert sha(git('remote', 'get-url', '--push', 'origin').strip()) == intent['origin_push_url_sha256']
    assert binding(SOURCE) == intent['source_pin'] and STATE.read_bytes() == state_bytes
    assert local_snapshot() == intent['local_snapshot']
    return refs


def finish(folder, intent):
    locator = Path(intent['attempt_locator'])
    assert json.loads(locator.read_bytes()) == {'intent': binding(folder/'intent.json')}
    suffix = now().strftime('%Y%m%dT%H%M%S%fZ')
    refs = observe(folder, intent, intent['new_marker']['oid'], 'reconcile-'+suffix, allow_updated=True)
    assert marker(intent['new_marker']['oid']) == intent['new_marker']
    age = now().timestamp()-intent['new_marker']['timestamp']
    assert 0 <= age < 3*3600, 'Published replacement marker is not live'
    old_bytes = (folder/'state-before.json').read_bytes()
    updated = encoded(expected_state(json.loads(old_bytes), intent['new_marker'], folder/'renewal-receipt.json'))
    if STATE.read_bytes() == old_bytes:
        assert binding(SOURCE) == intent['source_pin'] and local_snapshot() == intent['local_snapshot']
        temporary = folder/'state-after.prepared.json'
        if temporary.exists():
            assert temporary.read_bytes() == updated
        else:
            put(temporary, updated)
        os.chmod(temporary, intent['state_mode'])
        assert STATE.read_bytes() == old_bytes
        os.replace(temporary, STATE)  # Only the existing mutable release ledger changes.
    assert STATE.read_bytes() == updated and binding(SOURCE) == intent['source_pin']
    assert local_snapshot() == intent['local_snapshot']
    after = folder/'state-after.json'
    if after.exists():
        assert after.read_bytes() == updated
    else:
        put(after, updated)
    result = {'schema': 'living-flora-owned-lap-renewal/v1', 'complete': True, 'pr': PR,
              'branch': BRANCH, 'owner': OWNER, 'old_marker': intent['old_marker'],
              'new_marker': intent['new_marker'], 'intent': binding(folder/'intent.json'),
              'source_pin_unchanged': intent['source_pin'], 'state_before': binding(folder/'state-before.json'),
              'state_after': binding(after), 'observed_remote_refs': refs,
              'attempt_locator': binding(locator),
              'records': {q.name: binding(q) for q in sorted(folder.iterdir())
                          if q.is_file() and q.name != 'renewal-receipt.json'},
              'only_metadata_marker_pushed': True, 'app_HEAD_index_unchanged': True,
              'one_push_attempt_only': True, 'reconciled_at_utc': suffix,
              'Native_or_release_pass_claimed': False}
    receipt = folder/'renewal-receipt.json'
    if receipt.exists():
        previous = json.loads(receipt.read_bytes())
        assert previous['intent'] == result['intent'] and previous['state_after'] == result['state_after']
        result['prior_renewal_receipt'] = binding(receipt)
        return put(folder/('reconciliation-'+suffix+'.json'), encoded(result))
    return put(receipt, encoded(result))


def renew(folder, old_oid):
    assert not folder.exists() and not folder.is_symlink()
    locator = W/('living-flora-lap-renewal-pr2500-'+old_oid+'.attempt.json')
    assert not locator.exists() and not locator.is_symlink(), 'Prior attempt: reconcile it; never repeat a push'
    assert sha(TICKET.read_bytes()) == TICKET_SHA and sha(READER.read_bytes()) == READER_SHA
    origin = git('remote', 'get-url', '--push', 'origin').decode().strip()
    assert origin in ('https://github.com/kevinrhaas/chicago.git', 'https://github.com/kevinrhaas/chicago',
                      'git@github.com:kevinrhaas/chicago.git'), 'Unexpected push destination'
    saved = json.loads(STATE.read_bytes())
    assert saved['lap_marker_oid'] == old_oid and saved['lap_marker_ref'] == REF
    old = marker(old_oid)
    assert 0 <= now().timestamp()-old['timestamp'] < 3*3600, 'Old own marker is already stale'
    folder.mkdir()
    retained = {
        'state_before': put(folder/'state-before.json', STATE.read_bytes()),
        'source_before': put(folder/'source-before.json', SOURCE.read_bytes()),
        'ticket_protocol': put(folder/'ticket-protocol.mjs', TICKET.read_bytes()),
        'helper': put(folder/'helper.py', Path(__file__).resolve().read_bytes()),
        'api_reader': put(folder/'github-api-reader.py', READER.read_bytes()),
        'old_marker_object': put(folder/'old-marker.commit', git('cat-file', 'commit', old_oid)),
    }
    intent = {'schema': 'living-flora-owned-lap-renewal-intent/v1', 'pr': PR, 'branch': BRANCH,
              'owner': OWNER, 'old_marker': old, 'source_pin': binding(SOURCE),
              'helper': binding(Path(__file__).resolve()), 'local_snapshot': local_snapshot(),
              'retained_inputs': retained, 'state_mode': stat.S_IMODE(STATE.stat().st_mode),
              'origin_push_url_sha256': sha(origin.encode()),
              'attempt_locator': str(locator), 'started_utc': now().isoformat()}
    observe(folder, intent, old_oid, 'before')
    source = TICKET.read_text()
    def function(name):
        start = source.index('function '+name+'(')
        return source[start:source.index('\n}\n', start)+2]
    assert 'const RUN_HOURS = 3;' in source and 'ageHours !== null && ageHours > RUN_HOURS' in source
    program = ("import { spawnSync } from 'node:child_process';\nconst ROOT="+json.dumps(str(R))+";\n"
               + '\n'.join(function(name) for name in ('gitTry', 'runUrl', 'markerCommit'))
               + '\nconst by='+json.dumps(OWNER)+"+` ${new Date().toLocaleString('en-US', { timeZone: 'America/Chicago' })} CT`;\n"
               + "const oid=markerCommit('lap PR #2500',by,runUrl());if(!oid)throw Error('No marker created');console.log(oid);\n")
    retained['marker_program'] = put(folder/'original-marker-protocol-only.mjs', program.encode())
    new_oid = subprocess.check_output([str(W/'node22/bin/node'), str(folder/'original-marker-protocol-only.mjs')],
                                      cwd=W, env=environment(), timeout=70).decode().strip()
    new = marker(new_oid)
    retained['new_marker_object'] = put(folder/'new-marker.commit', git('cat-file', 'commit', new_oid))
    assert new_oid != old_oid and 0 <= now().timestamp()-new['timestamp'] < 90
    intent['new_marker'] = new
    command = ['git', '--no-optional-locks', 'push', '--porcelain', '--force-with-lease='+REF+':'+old_oid,
               'origin', new_oid+':'+REF]
    intent['command'] = command
    put(folder/'intent.json', encoded(intent))
    observe(folder, intent, old_oid, 'immediate-pre-push')
    put(locator, encoded({'intent': binding(folder/'intent.json')}))  # Durable, exclusive one-attempt boundary.
    try:
        result = subprocess.run(command, cwd=R, env=environment(), capture_output=True, timeout=30)
        stdout, stderr, code, timed_out = result.stdout, result.stderr, result.returncode, False
    except subprocess.TimeoutExpired as error:
        stdout, stderr, code, timed_out = error.stdout or b'', error.stderr or b'', None, True
    put(folder/'push-stdout.log', stdout)
    put(folder/'push-stderr.log', stderr)
    put(folder/'push-result.json', encoded({'command': command, 'exit_code': code, 'timed_out': timed_out,
                                          'no_retry_attempted': True, 'utc': now().isoformat()}))
    return finish(folder, intent)  # Observation may reconcile uncertainty; it never pushes again.


def main():
    sys.dont_write_bytecode = True
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('renew', 'reconcile'))
    parser.add_argument('--artifact-dir', required=True)
    parser.add_argument('--expected-old-oid')
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    assert args.execute, 'Every executable phase requires --execute'
    folder = Path(args.artifact_dir).resolve()
    assert folder.parent == W and re.fullmatch(r'living-flora-owned-lap-renewal-[A-Za-z0-9_-]+', folder.name)
    if args.action == 'renew':
        assert args.expected_old_oid and re.fullmatch('[0-9a-f]{40}', args.expected_old_oid)
        result = renew(folder, args.expected_old_oid)
    else:
        assert args.expected_old_oid is None
        intent = json.loads((folder/'intent.json').read_bytes())
        result = finish(folder, intent)
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
