"""Bind release evidence to the frozen current source and its actual precommit gate.

Importing is inert. load() reads local evidence/Git only; it never fetches,
checks out, stages, resets, regenerates, commits, or follows historical helpers.
Canonical functional refreshes need actual automation witnesses; they inherit
no local before-commit Native pass for the automation-created head.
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
git_env.update(GIT_NO_LAZY_FETCH='1', GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0')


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


def counts(body):
    steps = declaration(body)
    return {'runtime_steps': len(steps), 'every_part_steps': sum(steps),
            'declared_steps': len(steps)-sum(steps)}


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
    for field in ('runtime_steps', 'every_part_steps', 'declared_steps'):
        assert type(p[field]) is int and p[field] >= 0, field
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
    check = git('show', manual_head+':chicago/4d/tools/check.sh')
    final_check = git('show', p['head']+':chicago/4d/tools/check.sh')
    manual_counts, final_counts = counts(check), counts(final_check)
    assert manual_counts == {'runtime_steps': 1475, 'every_part_steps': 3, 'declared_steps': 1472}
    assert {field: p[field] for field in final_counts} == final_counts
    manual_to_final_folds = None
    manual_to_final_canonical = None
    try:
        manual_to_final_folds = verify_folds(R, manual_tree, p['tree'])
    except AssertionError as error:
        if 'canonical_refresh_certificate' not in p:
            raise AssertionError(
                'Functional source changes after the Native-qualified manual commit require '
                'fresh complete Native or a verified actual canonical-refresh certificate; '
                'an arbitrary functional descendant cannot reuse this receipt'
            ) from error
    if 'canonical_refresh_certificate' in p:
        from living_flora_canonical_refresh import verify
        certificate = work_file(p['canonical_refresh_certificate'])
        certificate_sha = p['canonical_refresh_certificate_sha256']
        assert re.fullmatch(r'[0-9a-f]{64}', certificate_sha)
        assert digest(certificate) == certificate_sha
        canonical_base = p['canonical_refresh']['base']
        assert re.fullmatch(r'[0-9a-f]{40}', canonical_base)
        manual_to_final_canonical = verify(R, W, certificate, receipt, final_head=p['head'])
        assert manual_to_final_canonical['complete'] is True
        assert digest(certificate) == certificate_sha, 'Canonical certificate changed while verifying'
        for field, value in (('head', p['head']), ('tree', p['tree']), ('base', canonical_base),
                             ('pr', p['pr']), ('branch', p['branch']),
                             ('manual_head', manual_head), ('manual_tree', manual_tree),
                             ('manual_counts', manual_counts), ('final_counts', final_counts)):
            assert manual_to_final_canonical[field] == value, field
        assert manual_to_final_canonical['chain'], 'An actual canonical edge is required'
        assert manual_to_final_canonical['no_local_before_automation_commit_pass_claimed'] is True
        assert manual_to_final_canonical['no_local_native_pass_for_automation_head'] is True
        assert manual_to_final_canonical['release_qualification_claimed'] is False
    assert manual_to_final_folds is not None or manual_to_final_canonical is not None
    origin = native['source']
    assert origin['head_before_commit'] == receipt['parent']
    assert origin['base'] == p['base'], 'The original pre-work policy baseline must stay bound'
    assert origin['candidate_tree'] == manual_tree and origin['branch'] == p['branch']
    for field in ('runtime_steps', 'every_part_steps'):
        assert origin[field] == manual_counts[field], field
    assert origin['manual_commit_created'] is False
    for name, sha in origin['source_sha256'].items():
        source_path(name)
        assert hashlib.sha256(git('show', manual_head+':'+name)).hexdigest() == sha, name
    assert hashlib.sha256(check).hexdigest() == native['original_check_sha256']
    steps = declaration(check)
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
    assert sum(count for k, n, count in positive) - (len(positive)-1)*manual_counts['every_part_steps'] == manual_counts['runtime_steps']
    assert completed <= iso(receipt['committed_at']), 'Native finished after the manual-commit receipt'
    # Git records commit instants in whole seconds; receipt ordering retains the
    # finer timestamp without rejecting a gate and commit in the same second.
    commit_second = int(git('show', '-s', '--format=%ct', manual_head).decode())
    assert int(completed.timestamp()) <= commit_second <= int(iso(receipt['committed_at']).timestamp())
    execution = None
    if ('execution_layout' in origin or origin.get('native_execution_root',str(R)) != str(R)
            or native.get('execution_root',str(R)) != str(R)):
        post_reader = Path(origin['execution_post_verifier']['path']).resolve()
        if post_reader == W/'living_flora_native_execution_post_r8.py':
            from living_flora_native_execution_post_r8 import verify
        else:
            assert post_reader == W/'living_flora_native_execution_post.py'
            from living_flora_native_execution_post import verify
        assert origin['primary_layout_scope'] == 'manual-checkout-only'
        candidate_path = work_file(receipt['source_pin'])
        assert digest(candidate_path) == receipt['source_pin_sha256']
        assert json.loads(candidate_path.read_text()) == origin
        execution = verify(origin, native_path, receipt['native_execution_post'])
        assert execution == receipt['native_execution_proof']
        assert execution['complete'] is True and execution['manual_root'] == str(R)
        assert execution['execution_root'] == origin['native_execution_root'] == '/dev/shm/living-flora-native-source-r7'
        assert execution['publication_root'] == execution['execution_root']+'/site/4d'
        assert execution['no_local_primary_native_claim'] is True
        assert receipt['native_execution_root'] == execution['execution_root'] and receipt['manual_root'] == str(R)
        cache_row = receipt['manual_data_cache_post_native']; cache_path = work_file(cache_row['path'])
        assert digest(cache_path) == cache_row['sha256']
        assert cache_path == work_file(origin['required_data_cache_post_native'])
        cached = json.loads(cache_path.read_text()); nb = cached['native_binding']
        assert cached['schema'] == 'living-flora-data-cache-layout/v1' and cached['complete'] is True
        assert cached['phase'] == 'post-native' and cached['tree'] == manual_tree and cached['head'] == origin['base']
        assert cached['baseline'] == origin['data_cache_layout'] and cached['primary_layout_scope'] == 'manual-checkout-only'
        for row in (cached['baseline'],cached['inventory'],cached['helper']):
            assert digest(work_file(row['path'])) == row['sha256']
        cache_baseline = json.loads(work_file(cached['baseline']['path']).read_text())
        assert cached['mount'] == cache_baseline['mount'] and cached['data_merkle_sha256'] == cache_baseline['data_merkle_sha256']
        assert nb['qualification'] == {'path':str(native_path),'sha256':digest(native_path)}
        assert nb['candidate'] == {'path':str(candidate_path),'sha256':digest(candidate_path)}
        assert nb['execution_post'] == receipt['native_execution_post'] and nb['execution_root'] == execution['execution_root']
        assert nb['Native_uses_this_manual_cache'] is False
        assert iso(cached['utc']) <= iso(receipt['committed_at']) and completed <= iso(cached['utc'])
    p['manual_head'] = manual_head
    p['manual_tree'] = manual_tree
    p['manual_counts'] = manual_counts
    p['manual_native_execution'] = execution
    p['final_counts'] = final_counts
    p['manual_to_final_official_folds'] = manual_to_final_folds
    p['manual_to_final_canonical_refresh'] = manual_to_final_canonical
    return p
