"""Actual B/H/D merge-additions/date-parser fixture; never edit primary source.

The original merge helper mutates only fresh /dev/shm fixture Git indexes/files.
Original compile_liberties.parse is imported with bytecode writing disabled; all
its real source/scope inputs are read-only. This is targeted merge metadata QA,
not Native, an application build, a commit, or a release qualification.
"""
import datetime
import difflib
import gzip
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
W = Path('/workspace/work')
R = W/'living-flora'
OUT = W/'living-flora-recorded-merge-repro-r1'
FIX = Path('/dev/shm/living-flora-recorded-merge-repro-r1')
DOC = 'chicago/4d/docs/LIBERTIES.md'
REFS = {
    'base': '8b2ca2a1bfc62a9831109308c7059a55b67b1a9a',
    'ours': '0a6f076ef01b487b9bae9fd4b894f75b4f8a4892',
    'theirs': '79c238dca750617a1d262f6354346f6c4f2f165d',
}
INPUT_HASHES = {
    'base': '4ab5547ee4860a8a4f742aba59e6d27aa47177e6159dcef7b807908fc4db4061',
    'ours': 'a38b41b89e353ba39c4a12a4fff9379afcf091e7853ba36c27a65179d011fa26',
    'theirs': '7bcfdde01ba4f2a70b7fa57ebca2550b3980f4452029218c90eed4b8a3f90443',
}
OWN = ('L-living-plant-wind-3866', 'L-wild-vine-seasons-3866', 'L-wabansia-garden-3866')
MERGE = R/'chicago/4d/tools/merge_additions.py'
COMPILER = R/'chicago/4d/tools/compile_liberties.py'
env = dict(os.environ)
for key in ('GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR'):
    env.pop(key, None)
env.update(GIT_NO_LAZY_FETCH='1', GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0',
           PYTHONDONTWRITEBYTECODE='1', GIT_CONFIG_NOSYSTEM='1',
           GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_SYSTEM='/dev/null',
           GIT_CONFIG_COUNT='2', GIT_CONFIG_KEY_0='core.hooksPath', GIT_CONFIG_VALUE_0='/dev/null',
           GIT_CONFIG_KEY_1='core.fsmonitor', GIT_CONFIG_VALUE_1='false')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(args, *, at=R, data=None, check=True):
    result = subprocess.run(args, cwd=at, env=env, input=data, capture_output=True)
    if check:
        assert result.returncode == 0, (args, result.returncode, result.stderr.decode(errors='replace'))
    return result


def git(*args, at=R, data=None):
    return run(['git', '--no-optional-locks', *args], at=at, data=data).stdout


def save(name, data):
    path = OUT/name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(data)
    return {'path': str(path), 'sha256': sha(data), 'bytes': len(data)}


def record_map(entries):
    result = {e['id']: e for e in entries}
    assert len(result) == len(entries)
    return result


def logical_hash(value):
    return sha(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())


def main():
    assert not OUT.exists() and not FIX.exists(), 'Preserve a prior attempt; use a new explicit revision'
    OUT.mkdir(); FIX.mkdir()
    source_before = {str(p): sha(p.read_bytes()) for p in (MERGE, COMPILER)}
    inputs, inputs_retained = {}, {}
    for key, ref in REFS.items():
        body = git('show', ref+':'+DOC)
        assert sha(body) == INPUT_HASHES[key]
        inputs[key] = body
        inputs_retained[key] = {'ref': ref, 'source_path': DOC, 'uncompressed_sha256': sha(body),
            'uncompressed_bytes': len(body), 'gzip': save('inputs/'+key+'.md.gz', gzip.compress(body, mtime=0))}
    for p in (MERGE, COMPILER):
        save('original-tools/'+p.name, p.read_bytes())
        assert git('show', REFS['theirs']+':chicago/4d/tools/'+p.name) == p.read_bytes(), ('Original tool changed in actual Dev', str(p))
    save('original-tools/readable_text.py', (COMPILER.parent/'readable_text.py').read_bytes())
    save('original-tools/compile_summaries.py', (COMPILER.parent/'compile_summaries.py').read_bytes())

    spec = importlib.util.spec_from_file_location('living_flora_original_liberty_parser', COMPILER)
    compiler = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(compiler)
    assert compiler.DATE.pattern == r'(\d{4}-\d{2}-\d{2})'
    # Dates/fields are tested through the real parser. Passing no known structure
    # table consistently keeps subjects empty, while default REAL scope callbacks
    # remain active; no parser function/date/assertion is modified or stubbed.
    def parse(body):
        entries, problems = compiler.parse(body.decode(), {})
        return record_map(entries), problems

    print('Original parser loaded, original tools/input hashes verified', flush=True)
    upstream, upstream_problems = parse(inputs['theirs'])
    original_own, own_problems = parse(inputs['ours'])
    assert not upstream_problems and not own_problems, (upstream_problems, own_problems)
    assert set(OWN) <= set(original_own) and not (set(OWN) & set(upstream))
    assert inputs['ours'].startswith(inputs['base'])
    tagged = inputs['ours'].decode()
    replacements = []
    heads = list(compiler.HEADING.finditer(tagged))
    for lid in reversed(OWN):
        match = next(m for m in heads if m[1] == lid)
        index = heads.index(match)
        stop = heads[index+1].start() if index+1 < len(heads) else len(tagged)
        body = tagged[match.end():stop]
        before = '**Recorded:** 2026-11-29.\n'
        after = f'**Recorded:** 2026-11-29 ({lid}).\n'
        assert body.count(before) == 1
        tagged = tagged[:match.end()] + body.replace(before, after) + tagged[stop:]
        replacements.append({'id': lid, 'before': before.strip(), 'after': after.strip()})
    tagged = tagged.encode()
    patch = ''.join(difflib.unified_diff(inputs['ours'].decode().splitlines(True), tagged.decode().splitlines(True),
        fromfile='a/'+DOC, tofile='b/'+DOC)).encode()
    assert sum(line.startswith(b'-**Recorded:') for line in patch.splitlines()) == 3
    assert sum(line.startswith(b'+**Recorded:') for line in patch.splitlines()) == 3
    own_patch = save('own-recorded-lines-only.patch', patch)
    own_block = save('own-three-blocks-tagged.md', tagged[len(inputs['base']):])
    tagged_records, tagged_problems = parse(tagged)
    assert not tagged_problems
    assert set(tagged_records) == set(original_own)
    for lid, row in original_own.items():
        if lid not in OWN:
            assert tagged_records[lid] == row
            continue
        expected = json.loads(json.dumps(row))
        for field in expected['fields']:
            if field['label'].lower() == 'recorded':
                assert field['text'] == '2026-11-29.'
                field['text'] = f'2026-11-29 ({lid}).'
        assert expected == tagged_records[lid] and tagged_records[lid]['recorded'] == '2026-11-29'

    def merge_case(label, ours, theirs):
        case = FIX/label; case.mkdir()
        git('init', '-q', at=case)
        path = case/DOC; path.parent.mkdir(parents=True)
        path.write_bytes(b'fixture index contains actual stages1/2/3; the original helper recomputes the merge\n')
        blobs = []
        for stage, body in enumerate((inputs['base'], ours, theirs), 1):
            oid = git('hash-object', '-w', '--stdin', at=case, data=body).decode().strip()
            blobs.append(oid)
            git('update-index', '--index-info', at=case, data=f'100644 {oid} {stage}\t{DOC}\n'.encode())
        for name, body in (('ours.md', ours), ('base.md', inputs['base']), ('theirs.md', theirs)):
            (case/name).write_bytes(body)
        diff3 = run(['git', '--no-optional-locks', 'merge-file', '--stdout', '--diff3',
            '-L', 'ours', '-L', 'base', '-L', 'theirs', 'ours.md', 'base.md', 'theirs.md'], at=case, check=False)
        positions = [m.start() for m in re.finditer(rb'^<<<<<<< ours$', diff3.stdout, re.M)]
        assert positions
        conflict = diff3.stdout[positions[-1]:]
        save(label+'-diff3-conflict-and-suffix.txt', conflict)
        command = [sys.executable, str(MERGE), '--resolve', DOC]
        result = run(command, at=case, check=False)
        raw_log = result.stdout + result.stderr
        log = save(label+'-original-helper.log', raw_log)
        assert result.returncode == 0 and b'kept both' in raw_log
        assert not git('ls-files', '--unmerged', at=case).strip()
        merged = path.read_bytes()
        assert git('show', ':'+DOC, at=case) == merged
        rows, problems = parse(merged)
        return merged, rows, problems, {'case': label, 'fixture': str(case), 'command': command,
            'exit_code': result.returncode, 'log': log, 'input_blob_oids_stage1_2_3': blobs,
            'diff3_exit_code': diff3.returncode, 'records': len(rows), 'problems': problems,
            'merged_sha256': sha(merged), 'own_recorded': {lid: rows[lid]['recorded'] for lid in OWN}}

    broken, broken_rows, broken_problems, broken_result = merge_case('current-plain-recorded', inputs['ours'], inputs['theirs'])
    assert broken_problems == ['L-wabansia-garden-3866: no Recorded date'], broken_problems
    assert len(broken_rows) == len(upstream) + 3 == 1305
    assert all(broken_rows[k] == v for k, v in upstream.items()), 'Original merge also changed upstream rows'
    assert broken_rows[OWN[-1]]['recorded'] is None
    save('current-original-merged.md.gz', gzip.compress(broken, mtime=0))
    print(json.dumps(broken_result), flush=True)
    expected, expected_rows, expected_problems, fixed_result = merge_case('proposed-unique-recorded', tagged, inputs['theirs'])
    assert not expected_problems
    assert len(expected_rows) == len(upstream) + 3 == 1305
    assert all(expected_rows[k] == v for k, v in upstream.items())
    assert all(expected_rows[k] == tagged_records[k] for k in OWN)
    expected_binding = save('expected-original-helper-merged.md.gz', gzip.compress(expected, mtime=0))
    print(json.dumps(fixed_result), flush=True)
    reverse, reverse_rows, reverse_problems, reverse_result = merge_case('proposed-reversed-sides', inputs['theirs'], tagged)
    assert not reverse_problems and len(reverse_rows) == 1305
    assert all(reverse_rows[k] == v for k, v in upstream.items())
    assert all(reverse_rows[k] == tagged_records[k] for k in OWN)
    print(json.dumps(reverse_result), flush=True)
    assert all(sha(Path(p).read_bytes()) == h for p, h in source_before.items()), 'Primary original tools changed'
    # diff3 contains both dates INSIDE the addition conflict. The subsequent union
    # refinement collapses one identical footer: its retained copy belongs to the
    # following upstream entry. Prove the entire difference is that one lost line.
    plain_expected = expected
    for lid in OWN:
        before = f'**Recorded:** 2026-11-29 ({lid}).\n'.encode()
        assert plain_expected.count(before) == 1
        plain_expected = plain_expected.replace(before, b'**Recorded:** 2026-11-29.\n')
    boundary = b'**Ticket:** T-3866.\n**Recorded:** 2026-11-29.\n### L-pullman-court-1934'
    assert plain_expected.count(boundary) == 1
    assert plain_expected.replace(boundary, b'**Ticket:** T-3866.\n### L-pullman-court-1934') == broken
    witness = {
        'schema': 'living-flora-recorded-original-merge-reproduction/v1', 'complete': True,
        'scope': 'External targeted original merge/date-parser fixture only; no Native/application/release pass',
        'refs': REFS, 'inputs': inputs_retained, 'original_tools_sha256': source_before,
        'git_version': git('--version').decode().strip(), 'python': sys.version,
        'original_parser': str(COMPILER)+':parse', 'parser_known_structures': {},
        'parser_scope_callbacks': 'original real SCOPE_SOURCES, unmodified',
        'current_remote_failure_reproduced_exactly': True,
        'root_cause': 'Original diff3 contains both dates in the empty-base addition conflict. The following git merge-file --union refinement collapses one identical Recorded footer. Its retained copy belongs to the next upstream entry, leaving Wabansia without that field. Entire-output comparison proves exactly that one line is lost.',
        'recorded_date_value_unchanged': '2026-11-29', 'unique_own_value_suffixes': list(reversed(replacements)),
        'own_only_patch': own_patch, 'own_tagged_blocks': own_block,
        'upstream_records': len(upstream), 'merged_records': len(expected_rows),
        'all_upstream_original_parsed_rows_preserved': True,
        'upstream_rows_logical_sha256': logical_hash(upstream),
        'merged_upstream_projection_logical_sha256': logical_hash({k:expected_rows[k]for k in upstream}),
        'all_three_own_original_parsed_rows_preserved_except_explicit_recorded_text_suffix': True,
        'all_three_own_recorded_dates': {lid:expected_rows[lid]['recorded']for lid in OWN},
        'expected_merged_doc': {**expected_binding, 'encoding': 'gzip',
            'uncompressed_sha256': sha(expected), 'uncompressed_bytes': len(expected)},
        'cases': [broken_result, fixed_result, reverse_result],
        'primary_source_index_ref_or_E_mutations': False,
        'native_or_canonical_edge_or_release_qualification_claimed': False,
        'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    receipt = save('witness.json', (json.dumps(witness, indent=2)+'\n').encode())
    print(json.dumps({'witness':receipt,'own_only_patch':own_patch,'expected_merged':witness['expected_merged_doc']}), flush=True)


if __name__ == '__main__':
    main()
