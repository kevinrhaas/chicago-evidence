"""Run the unchanged original preflight on the pinned current canonical head.

Preparation/import is inert. Only an explicit run()/CLI call launches the real
tools/preflight.sh (including its original fetch, publisher and one supported
Native partition). This is supplemental preflight, not the whole final Native.
"""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import time
from pathlib import Path

APPROVED_PREFLIGHT_SHA256 = '5e6f907c827171e8496cfe83df22f4bd3caf0b0cb7c23a1e0da829ff2ab655fa'


def _digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def run(prefix='living-flora-final-canonical-preflight-part2of32', part='2/32'):
    """Retain a real, bounded current-head run; never reuse manual-head output."""
    from living_flora_source import load, W, R, A, git_env
    from living_flora_canonical_refresh import counts, declarations
    from vegetation_exact_note_folds import verify_folds

    assert re.fullmatch(r'living-flora-[A-Za-z0-9._-]+', prefix)
    match = re.fullmatch(r'(\d+)/(4|8|16|32)', part)
    assert match
    k, n = map(int, match.groups())
    assert 1 <= k <= n
    p = load()
    proof = p['manual_to_final_canonical_refresh']
    assert proof and proof['complete'] and proof['release_qualification_claimed'] is False
    assert proof['head'] == p['head'] and proof['tree'] == p['tree']
    expected_base = proof['base']  # p.base remains the original manual policy baseline.
    assert expected_base == p['canonical_refresh']['base']
    assert _digest(A/'tools/preflight.sh') == APPROVED_PREFLIGHT_SHA256

    def git(*args):
        return subprocess.check_output(['git', '--no-optional-locks', *args], cwd=R,
                                       env=git_env, text=True).strip()

    original_check = subprocess.check_output(['git', '--no-optional-locks', 'show',
        p['head']+':chicago/4d/tools/check.sh'], cwd=R, env=git_env)
    final_counts = counts(original_check)
    assert final_counts == proof['final_counts'] == p['final_counts']
    rows = declarations(original_check)
    expected_steps = sum(row.startswith('every_part ') or i % n == k-1
                         for i, row in enumerate(rows))
    base = W/prefix
    log, target = base.with_suffix('.log'), base.with_suffix('.json')
    assert not log.exists() and not target.exists(), 'Use a new prefix; retain earlier attempts unchanged'
    env = dict(git_env)
    env.update(
        PATH='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:'
             '/workspace/work/vegetation-venv/bin:'+env.get('PATH', ''),
        NODE_PATH='/workspace/work/node22/lib/node_modules',
        NPM_CONFIG_PREFIX='/workspace/work/node22',
        C4D_GATE_REQUIRE_READERS='1', C4D_GATE_REQUIRE_BASE='1', CHECK_DRIVERS_STRICT='1',
        CHECK_JOBS='4', CHECK_PART=part, CHECK_TIMINGS=str(base.with_suffix('.timings')),
        OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1',
        TMPDIR='/tmp/living-flora-native-tmp', BASE='origin/dev')
    Path(env['TMPDIR']).mkdir(parents=True, exist_ok=True)
    lock_path = W/'living-flora-original-preflight.lock'
    command = ['bash', 'tools/preflight.sh']
    start_time = datetime.datetime.now(datetime.timezone.utc).isoformat()
    start_wall_ns, start = time.time_ns(), time.monotonic()
    timed_out, code, error, after_ok = False, None, None, False
    internal, later_folds = [], None
    before_dev = git('rev-parse', 'refs/remotes/origin/dev')
    after_dev = None
    with lock_path.open('a+') as lock:
        # The original script uses three global /tmp names. The parent must also
        # serialize legacy preflight callers which do not know this new lock.
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            with log.open('xb') as stream:
                child = subprocess.Popen(command, cwd=A, env=env, stdout=stream,
                                         stderr=subprocess.STDOUT, start_new_session=True)
                try:
                    code = child.wait(timeout=590)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    os.killpg(child.pid, signal.SIGTERM)
                    try:
                        code = child.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        code = child.wait()
            for name in ('check', 'cl', 'ids'):
                source = Path('/tmp')/f'preflight-{name}.log'
                destination = W/(prefix+'-'+name+'.log')
                assert not destination.exists(), str(destination)
                if source.is_file() and source.stat().st_mtime_ns >= start_wall_ns:
                    shutil.copyfile(source, destination)
                    internal.append({'name': name, 'path': str(destination),
                                     'sha256': _digest(destination)})
            after = load()
            assert after['head'] == p['head'] and after['tree'] == p['tree']
            assert after['manual_to_final_canonical_refresh']['certificate'] == proof['certificate']
            assert _digest(A/'tools/preflight.sh') == APPROVED_PREFLIGHT_SHA256
            after_ok = True
            after_dev = git('rev-parse', 'refs/remotes/origin/dev')
            # The original fetch remains original. A new functional Dev delta is
            # recorded as a refused preflight qualification, not silently folded
            # into a claim about the pinned candidate.
            later_folds = verify_folds(R, expected_base, after_dev)
            assert git('merge-base', 'origin/dev', 'HEAD') == expected_base
        except Exception as failure:
            error = f'{type(failure).__name__}: {failure}'

    raw = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text(errors='replace')) if log.exists() else ''
    good = code == 0 and not timed_out and error is None and after_ok
    good = good and bool(re.search(r'^PREFLIGHT PASS\b', raw, re.M))
    good = good and not re.search(r'^PREFLIGHT FAIL\b', raw, re.M)
    good = bool(good and {row['name'] for row in internal} == {'check', 'cl', 'ids'})
    if good:
        sub = next(row for row in internal if row['name'] == 'check')
        native_text = re.sub(r'\x1b\[[0-9;]*m', '', Path(sub['path']).read_text(errors='replace'))
        footer = re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$', native_text, re.M)
        good = footer == [(part, str(expected_steps))] and 'CHECK FAIL —' not in native_text
        if not good:
            error = 'Original current-head Native partition footer is missing or disagrees with its own declarations'
    receipt = {
        'complete': bool(good), 'kind': 'preflight', 'part': part, 'passed': bool(good),
        'exit_code': code, 'timed_out': timed_out, 'seconds': round(time.monotonic()-start, 2),
        'head': p['head'], 'tree': p['tree'], 'source_tree': p['tree'], 'pr': p['pr'],
        'original_policy_base': p['base'], 'integration_base': expected_base,
        'remote_dev_before_original_fetch': before_dev, 'remote_dev_after_original_fetch': after_dev,
        'only_exact_official_folds_after_integration_base': later_folds,
        'actual_preflight_merge_base': expected_base if good else None,
        'log': str(log), 'log_sha256': _digest(log) if log.exists() else None,
        'internal_logs': internal, 'command': command,
        'original_preflight_sha256': APPROVED_PREFLIGHT_SHA256,
        'original_check_sha256': hashlib.sha256(original_check).hexdigest(),
        'expected_partition_steps': expected_steps, 'final_counts': final_counts,
        'manual_counts': proof['manual_counts'], 'outer_cap_seconds': 590,
        'strict_real_readers': True, 'strict_base': True, 'jobs': 4,
        'source_guard_passed_before_and_after': after_ok,
        'canonical_refresh_certificate': proof['certificate'],
        'full_native_before_manual_commit': p['native_qualification'],
        'full_native_qualification_sha256': _digest(W/p['native_qualification']),
        'full_local_native_on_automation_head_claimed': False,
        'fresh_complete_final_head_native_ci_still_required': True,
        'started_utc': start_time, 'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'error': error,
        'scope': 'Real original committed-current-head preflight, with one supported Native partition and both PR-only checks. Manual full Native stays bound to its manual tree; all fresh final-head CI/smoke/perf/visual gates remain separate.'}
    with target.open('x') as stream:
        stream.write(json.dumps(receipt, indent=2)+'\n')
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prefix', default='living-flora-final-canonical-preflight-part2of32')
    parser.add_argument('--part', default='2/32')
    args = parser.parse_args()
    receipt = run(args.prefix, args.part)
    print(json.dumps(receipt, indent=2), flush=True)
    return 0 if receipt['complete'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
