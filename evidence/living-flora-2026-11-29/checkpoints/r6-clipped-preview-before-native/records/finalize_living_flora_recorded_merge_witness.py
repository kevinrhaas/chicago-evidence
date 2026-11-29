"""Recheck retained original-helper fixtures and the exact D+own R6 candidate.

This reads primary original parser code/data only, with bytecode disabled. It
does not alter primary/E/index/refs. Native and release proof remain separate.
"""
import datetime
import gzip
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
W = Path('/workspace/work/living-flora-recorded-merge-repro-r1')
R = Path('/workspace/work/living-flora')
OWN = ('L-living-plant-wind-3866', 'L-wild-vine-seasons-3866', 'L-wabansia-garden-3866')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def bound(path):
    return {'path': str(path), 'sha256': sha(path.read_bytes()), 'bytes': path.stat().st_size}


def logical(value):
    return sha(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())


def main():
    target = W/'witness.json'
    assert not target.exists()
    compiler = R/'chicago/4d/tools/compile_liberties.py'
    merge = R/'chicago/4d/tools/merge_additions.py'
    assert compiler.read_bytes() == (W/'original-tools/compile_liberties.py').read_bytes()
    assert merge.read_bytes() == (W/'original-tools/merge_additions.py').read_bytes()
    spec = importlib.util.spec_from_file_location('living_flora_final_original_date_parser', compiler)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.DATE.pattern == r'(\d{4}-\d{2}-\d{2})'

    def parse(data):
        rows, problems = module.parse(data.decode(), {})
        indexed = {row['id']: row for row in rows}
        assert len(indexed) == len(rows)
        return indexed, problems

    d = gzip.decompress((W/'inputs/theirs.md.gz').read_bytes())
    tagged = (W/'own-three-blocks-tagged.md').read_bytes()
    stacked = gzip.decompress((W/'expected-append-to-current-dev.md.gz').read_bytes())
    expected_union = gzip.decompress((W/'expected-original-helper-merged.md.gz').read_bytes())
    broken = gzip.decompress((W/'current-original-merged.md.gz').read_bytes())
    reverse = Path('/dev/shm/living-flora-recorded-merge-repro-r1/proposed-reversed-sides/chicago/4d/docs/LIBERTIES.md').read_bytes()
    assert sha(d) == '7bcfdde01ba4f2a70b7fa57ebca2550b3980f4452029218c90eed4b8a3f90443'
    assert stacked == d+tagged and sha(stacked) == 'c009fc7f9d0adca57a0ab790a05a04f8e90b5587058a5448fa2534f2bd685da2'
    assert sha(expected_union) == 'ec14d55ba53a6c2094b09f83cf09de118789b1e2545f493d1bcc0932e61ce083'
    assert sha(broken) == '470a8b335b0c2f48721a4107ade70fb77eeaeda00892fdc5b2389af1a6fa7f21'
    plain = expected_union
    for lid in OWN:
        before = f'**Recorded:** 2026-11-29 ({lid}).\n'.encode()
        assert plain.count(before) == 1
        plain = plain.replace(before, b'**Recorded:** 2026-11-29.\n')
    boundary = b'**Ticket:** T-3866.\n**Recorded:** 2026-11-29.\n### L-pullman-court-1934'
    assert plain.count(boundary) == 1
    assert plain.replace(boundary, b'**Ticket:** T-3866.\n### L-pullman-court-1934') == broken
    own_rows, own_problems = parse(b'## Per-subject liberties\n'+tagged)
    assert not own_problems and set(own_rows) == set(OWN)
    upstream, upstream_problems = parse(d)
    assert not upstream_problems and len(upstream) == 1302
    print('Original parser: actual upstream1302rows and tagged own3rows clean', flush=True)
    results = []
    for name, data, expected_problems in (
        ('literal-current-dev-plus-tagged-own', stacked, []),
        ('original-helper-unique-recorded', expected_union, []),
        ('original-helper-reversed-sides', reverse, []),
        ('original-helper-original-plain-failure', broken, ['L-wabansia-garden-3866: no Recorded date'])):
        rows, problems = parse(data)
        assert problems == expected_problems and len(rows) == 1305, (name, problems)
        assert all(rows[key] == value for key, value in upstream.items())
        if not problems:
            assert all(rows[key] == own_rows[key] for key in OWN)
            assert all(rows[key]['recorded'] == '2026-11-29' for key in OWN)
        result = {'case': name, 'records': len(rows), 'problems': problems,
            'all1302upstream_original_parsed_rows_preserved': True,
            'upstream_projection_logical_sha256': logical({k:rows[k]for k in upstream}),
            'own_recorded': {key: rows[key]['recorded'] for key in OWN},
            'uncompressed_sha256': sha(data), 'uncompressed_bytes': len(data)}
        results.append(result)
        print(json.dumps(result), flush=True)
    helpers = {p.name: bound(p) for p in (W/'original-tools/merge_additions.py', W/'original-tools/compile_liberties.py')}
    witness = {'schema': 'living-flora-recorded-original-merge-reproduction/v2',
        'complete': True, 'scope': 'Original merge/parser metadata fixture only; no Native, canonical source edge or release claim',
        'actual_refs': {'base': '8b2ca2a1bfc62a9831109308c7059a55b67b1a9a',
            'original_own': '0a6f076ef01b487b9bae9fd4b894f75b4f8a4892',
            'current_dev': '79c238dca750617a1d262f6354346f6c4f2f165d'},
        'original_tools': helpers, 'original_parser': str(compiler)+':parse',
        'parser_known_structures': {}, 'parser_scopes': 'Actual original default SCOPE_SOURCES callbacks, unmodified',
        'own_patch': bound(W/'own-recorded-lines-only.patch'), 'own_blocks': bound(W/'own-three-blocks-tagged.md'),
        'r6_candidate': {**bound(W/'expected-append-to-current-dev.md.gz'), 'encoding': 'gzip',
            'uncompressed_sha256': sha(stacked), 'uncompressed_bytes': len(stacked),
            'literal_entire_actual_dev_prefix_preserved': True},
        'original_helper_fix_fixture_only': {**bound(W/'expected-original-helper-merged.md.gz'),
            'uncompressed_sha256': sha(expected_union)},
        'root_cause': 'Original diff3 includes both identical Recorded lines in the empty-base addition conflict. The following git merge-file --union refinement collapses one duplicate footer, leaving its retained copy under the following upstream entry. Entire-result comparison isolates exactly one lost Wabansia Recorded line.',
        'diagnostic_correction': 'Initial driver ran and passed all three helper/parser case assertions, then exited1 on an incorrect assertion about the diff3 marker layout. That failed assertion is not a passing driver verdict. This finalizer rechecked all retained outputs through the unmodified original parser and corrected the exact lost-line diagnosis.',
        'initial_driver_exit_code': 1, 'targeted_results': results,
        'all_three_dates_unchanged': '2026-11-29', 'upstream_rows_logical_sha256': logical(upstream),
        'new_historical_date_claimed': False, 'primary_app_index_ref_or_E_writes': False,
        'native_or_canonical_edge_or_release_qualification_claimed': False,
        'utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    with target.open('x') as stream:
        stream.write(json.dumps(witness, indent=2)+'\n')
    print(json.dumps({'witness': bound(target), 'r6_candidate': witness['r6_candidate']}), flush=True)


if __name__ == '__main__':
    main()
