"""Bind release evidence to the frozen current source and its actual precommit gate.

Importing is inert. load() reads local evidence/Git only; it never fetches,
checks out, stages, resets, regenerates, commits, or follows historical helpers.
"""
import datetime
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from vegetation_exact_note_folds import verify_folds

W = Path('/workspace/work')
R = W/'living-flora'
A = R/'chicago/4d'
SOURCE = W/'living-flora-final-source.json'
git_env = dict(os.environ)
for _name in ('GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR'):
    git_env.pop(_name, None)


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def work_file(name):
    path = Path(name)
    path = (path if path.is_absolute() else W/path).resolve()
    assert path.is_relative_to(W) and path.is_file(), str(path)
    return path


def git(*args):
    return subprocess.check_output(['git', '--no-optional-locks', *args], cwd=R, env=git_env)


def iso(value):
    when = datetime.datetime.fromisoformat(value.replace('Z', '+00:00'))
    assert when.tzinfo is not None, value
    return when


def declaration(body):
    return [bool(match[1]) for line in body.decode().splitlines()
            if (match := re.match(r'^\s*(every_part\s+)?(step|selftest) ', line))]


def source_path(name):
    path = Path(name)
    assert not path.is_absolute() and '..' not in path.parts and '.git' not in path.parts, name
    return R/path


def load():
    p = json.loads(SOURCE.read_text())
    for key in ('head', 'tree', 'base'):
        assert re.fullmatch(r'[0-9a-f]{40}', p[key]), key
    assert isinstance(p['pr'], int) and p['pr'] > 0
    assert re.fullmatch(r'steward/[A-Za-z0-9_./-]+', p['branch'])
    assert (p['runtime_steps'], p['every_part_steps'], p['declared_steps']) == (1475, 3, 1472)
    assert git('rev-parse', 'HEAD').decode().strip() == p['head']
    assert git('rev-parse', p['head']+'^{tree}').decode().strip() == p['tree']
    subprocess.run(['git', '--no-optional-locks', 'diff', '--cached', '--quiet', p['tree']],
                   cwd=R, env=git_env, check=True)
    assert not git('status', '--porcelain').strip(), 'Frozen primary source/index is dirty'
    assert p['source_sha256'], 'Source byte bindings are required'
    for name, sha in p['source_sha256'].items():
        assert re.fullmatch(r'[0-9a-f]{64}', sha), name
        assert digest(source_path(name)) == sha, name
        assert hashlib.sha256(git('show', p['head']+':'+name)).hexdigest() == sha, name
    for name in p.get('source_absent', []):
        path = source_path(name)
        assert not path.exists() and not path.is_symlink(), name

    native_path = work_file(p['native_qualification'])
    receipt_path = work_file(p['manual_commit_receipt'])
    native = json.loads(native_path.read_text())
    receipt = json.loads(receipt_path.read_text())
    assert receipt['complete'] and native['complete'] and native['complete_before_manual_commit']
    assert work_file(receipt['native_qualification']) == native_path
    assert receipt['native_qualification_sha256'] == digest(native_path)
    for field, path in (('native_qualification_sha256', native_path),
                        ('manual_commit_receipt_sha256', receipt_path)):
        if field in p:
            assert p[field] == digest(path), field

    for key in ('head', 'tree', 'parent'):
        assert re.fullmatch(r'[0-9a-f]{40}', receipt[key]), key
    manual_head, manual_tree = receipt['head'], receipt['tree']
    assert git('rev-parse', manual_head+'^{tree}').decode().strip() == manual_tree
    assert git('show', '-s', '--format=%P', manual_head).decode().split() == [receipt['parent']]
    subprocess.run(['git', '--no-optional-locks', 'merge-base', '--is-ancestor', manual_head, p['head']],
                   cwd=R, env=git_env, check=True)
    try:
        manual_to_final_folds = verify_folds(R, manual_tree, p['tree'])
    except AssertionError as error:
        raise AssertionError(
            'Functional source changes after the Native-qualified manual commit require '
            'fresh complete Native and an authorized canonical source refresh; only an '
            'identical source tree or exact official pending-entry folds may reuse this receipt'
        ) from error
    origin = native['source']
    assert origin['head_before_commit'] == receipt['parent']
    assert origin['candidate_tree'] == manual_tree and origin['branch'] == p['branch']
    assert (origin['runtime_steps'], origin['every_part_steps']) == (p['runtime_steps'], p['every_part_steps'])
    assert origin['manual_commit_created'] is False
    for name, sha in origin['source_sha256'].items():
        source_path(name)
        assert hashlib.sha256(git('show', manual_head+':'+name)).hexdigest() == sha, name
    check = git('show', manual_head+':chicago/4d/tools/check.sh')
    assert hashlib.sha256(check).hexdigest() == native['original_check_sha256']
    steps = declaration(check)
    assert (len(steps), sum(steps), len(steps)-sum(steps)) == (
        p['runtime_steps'], p['every_part_steps'], p['declared_steps'])
    final_steps = declaration(git('show', p['head']+':chicago/4d/tools/check.sh'))
    assert (len(final_steps), sum(final_steps)) == (p['runtime_steps'], p['every_part_steps'])
    assert native['unique_runtime_steps'] == len(steps)
    assert native['outer_cap_seconds_per_original_part'] == 590
    assert native['all32_residues_exactly_once'] and native['coverage32'] == [1]*32

    positive = []
    completed = iso(native['utc'])
    for row in native['parts']:
        assert row['source_tree'] == manual_tree
        assert row['original_check_sha256'] == native['original_check_sha256']
        log = work_file(row['log'])
        assert digest(log) == row['log_sha256'], str(log)
        assert iso(row['utc']) <= completed
        if row['passed'] is not True:
            assert row['passed'] is False, row
            continue  # A retained negative never contributes to coverage.
        assert row['exit_code'] == 0 and row['timed_out'] is False
        assert row['strict_real_readers'] is True and row['strict_base'] is True
        assert row['jobs'] == native['jobs'] and row['seconds'] > 0
        part = re.fullmatch(r'(\d+)/(4|8|16|32)', row['part'])
        assert part, row['part']
        k, n = map(int, part.groups())
        assert 1 <= k <= n
        expected = sum(every or i % n == k-1 for i, every in enumerate(steps))
        assert row['steps'] == expected
        raw = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text(errors='replace'))
        footer = re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$', raw, re.M)
        assert footer == [(row['part'], str(expected))] and 'CHECK FAIL —' not in raw, str(log)
        positive.append((k, n, expected))
    assert positive
    assert [sum(i % n == k-1 for k, n, count in positive) for i in range(32)] == [1]*32
    assert sum(count for k, n, count in positive) - (len(positive)-1)*p['every_part_steps'] == p['runtime_steps']
    assert completed <= iso(receipt['committed_at']), 'Native finished after the manual-commit receipt'
    # Git records commit instants in whole seconds; receipt ordering retains the
    # finer timestamp without rejecting a gate and commit in the same second.
    commit_second = int(git('show', '-s', '--format=%ct', manual_head).decode())
    assert int(completed.timestamp()) <= commit_second <= int(iso(receipt['committed_at']).timestamp())
    p['manual_head'] = manual_head
    p['manual_tree'] = manual_tree
    p['manual_to_final_official_folds'] = manual_to_final_folds
    return p
