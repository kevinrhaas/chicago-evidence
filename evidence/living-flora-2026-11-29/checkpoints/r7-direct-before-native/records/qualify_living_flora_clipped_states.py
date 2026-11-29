#!/usr/bin/env python3
"""Rerun the unchanged clipped-state assertions on an actual qualified final source.

Importing is inert. Execution is a new CPU geometry/state qualification, never a
render, frame-time, Native, old-receipt inheritance or deployment qualification.
"""
import argparse
import datetime as dt
import difflib
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
W = Path('/workspace/work')
ORIGINAL = W/'review_living_flora_clipped_states.mjs'
ORIGINAL_SHA = '25b9ceb528790390fbee86380dcabbc4bb9b71dbc084bd297f820408c3573b5a'
OLD_RECEIPT = W/'living-flora-clipped-independent-review.json'
OLD_RECEIPT_SHA = 'f736ba600185c51fdb3e97897a3aba839bb670ed0d8d13dddc7d60d58030c0a1'
EXPECTED_MODEL_SHA = 'dcc4f79b1770d5ac91be7d63a58777c0fa27b90bfac7e316973d6d7f249ee483'
NODE = W/'node22/bin/node'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def binding(path):
    path = Path(path)
    return {'path': str(path), 'sha256': digest(path.read_bytes())}


def retain(path, data):
    path = Path(path)
    with path.open('xb') as stream:
        stream.write(data)
    return binding(path)


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True)+'\n').encode()


def in_work(path):
    path = Path(path).resolve()
    assert path.is_relative_to(W), path
    return path


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--artifact-dir', required=True, help='New directory below /workspace/work')
    parser.add_argument('--output', default=str(W/'living-flora-final-clipped-state-qualification.json'))
    args = parser.parse_args()
    folder, output = in_work(args.artifact_dir), in_work(args.output)
    assert folder.parent == W and folder.name.startswith('living-flora-final-clipped-state-')
    assert output.parent == W and output.name.startswith('living-flora-final-clipped-state-qualification')
    assert output.suffix == '.json', 'Only external task-scoped qualification outputs are allowed'
    assert not folder.exists() and not output.exists(), 'Qualification outputs must be new'
    assert folder != W and output.parent.is_dir()
    wrapper_path = Path(__file__).resolve()
    wrapper_bytes = wrapper_path.read_bytes()
    executed_wrapper = {'path': str(wrapper_path), 'sha256': digest(wrapper_bytes)}
    original = ORIGINAL.read_bytes()
    assert digest(original) == ORIGINAL_SHA, 'Original assertions changed; a new explicit review is required'
    assert digest(OLD_RECEIPT.read_bytes()) == OLD_RECEIPT_SHA, 'Historical receipt must remain immutable'
    # Deferred import: no source guard or app work happens by importing this wrapper.
    from living_flora_source import SOURCE, R, git, load
    source_before = SOURCE.read_bytes()
    before = load()
    assert SOURCE.read_bytes() == source_before, 'Final source pin changed during first guard'
    assert digest((R/'chicago/4d/renderers/web/js/tree-model.js').read_bytes()) == EXPECTED_MODEL_SHA
    identity = {key: before[key] for key in ('head', 'tree', 'pr', 'branch', 'base')}
    source_helper = binding(W/'living_flora_source.py')
    baseline = W/'living-flora-globe-foliage-20261129T201135Z/tree-model.js'
    assert baseline.is_file()
    folder.mkdir()
    started = utc()
    raw_output = folder/'raw-cpu-review.json'
    adapted_path = folder/'final-source-clipped-states.mjs'
    replacements = {
        b"const candidate = '/workspace/work/living-flora-wind/chicago/4d/renderers/web/js/tree-model.js';":
            b"const candidate = '/workspace/work/living-flora/chicago/4d/renderers/web/js/tree-model.js';",
        b"const out = '/workspace/work/living-flora-clipped-independent-review.json';":
            ('const out = '+json.dumps(str(raw_output))+';').encode(),
    }
    adapted = original
    for old, new in replacements.items():
        assert adapted.count(old) == 1, old
        adapted = adapted.replace(old, new, 1)
    # Reversibility makes the two exact declarations the entire allowed delta.
    restored = adapted
    for old, new in reversed(list(replacements.items())):
        assert restored.count(new) == 1, new
        restored = restored.replace(new, old, 1)
    assert restored == original
    files = {
        'wrapper': retain(folder/'qualify_living_flora_clipped_states.py', wrapper_bytes),
        'adapted_harness': retain(adapted_path, adapted),
        'adaptation_diff': retain(folder/'original-to-final-run.patch', ''.join(difflib.unified_diff(
            original.decode().splitlines(True), adapted.decode().splitlines(True),
            fromfile=str(ORIGINAL), tofile=str(adapted_path))).encode()),
        'source_pin': retain(folder/'final-source-pin.json', source_before),
        'source_guard_before': retain(folder/'source-guard-before.json', json_bytes(before)),
    }
    command = [str(NODE), str(adapted_path)]
    invocation = {'command': command, 'cwd': str(W), 'started_utc': started,
                  'wrapper': files['wrapper'], 'executed_wrapper': executed_wrapper,
                  'source_identity': identity, 'source_guard_helper': source_helper,
                  'original_harness': {'path': str(ORIGINAL), 'sha256': ORIGINAL_SHA},
                  'historical_receipt_not_inherited': {'path': str(OLD_RECEIPT), 'sha256': OLD_RECEIPT_SHA},
                  'adapted_harness': files['adapted_harness'], 'adaptation_diff': files['adaptation_diff']}
    files['invocation'] = retain(folder/'invocation.json', json_bytes(invocation))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    for key in ('GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR'):
        env.pop(key, None)
    result = subprocess.run(command, cwd=W, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    files['stdout'] = retain(folder/'stdout.log', result.stdout)
    files['stderr'] = retain(folder/'stderr.log', result.stderr)
    # A second full guard must pass even if Node reports a failure; neither
    # failed execution nor changed source may produce a passing qualification.
    after = load()
    assert {key: after[key] for key in identity} == identity
    assert SOURCE.read_bytes() == source_before, 'Final source pin changed during CPU qualification'
    assert binding(W/'living_flora_source.py') == source_helper
    assert digest(ORIGINAL.read_bytes()) == ORIGINAL_SHA
    assert digest(OLD_RECEIPT.read_bytes()) == OLD_RECEIPT_SHA
    assert digest(adapted_path.read_bytes()) == files['adapted_harness']['sha256']
    assert wrapper_path.read_bytes() == wrapper_bytes, 'Wrapper changed during qualification'
    files['source_guard_after'] = retain(folder/'source-guard-after.json', json_bytes(after))
    assert result.returncode == 0, f'Original assertions failed: exit {result.returncode}; see {folder}'
    raw_bytes = raw_output.read_bytes()
    raw = json.loads(raw_bytes)
    assert raw['schema'] == 'living-flora-clipped-independent-cpu-review/v1' and raw['complete'] is True
    assert raw['app_modified'] is False and raw['browser_launched'] is False and raw['native_gate_claimed'] is False
    assert raw['template_cases'] == 96 and len(raw['template_rows']) == 96
    assert {row['key'] for row in raw['template_rows']} == {'arborvitae','column','globe','standard'}
    assert {row['seed'] for row in raw['template_rows']} == {1,3866,98765}
    assert all(row['evergreen_seasons'] == 4 and row['dead_states'] == 2
               and row['deciduous_winter_leaf_area'] == 0 for row in raw['template_rows'])
    assert {row['level'] for row in raw['actual_primary_builder']} == {'full','balanced','light'}
    assert len(raw['actual_primary_builder']) == 3
    for row in raw['actual_primary_builder']:
        assert row['seasons'] == 4 and row['stems'] == 4 and row['summer_winter_independent'] is True
        assert row['fire_states'] == ['burned','LOD/cull','reset']
        assert row['upload_release_checked'] is (row['level'] == 'full')
    primary_inputs = []
    for row in raw['source_bindings']:
        path = Path(row['path']).resolve()
        assert digest(path.read_bytes()) == row['sha256']
        if path == baseline.resolve():
            assert row['sha256'] == 'acc973417e0bdf39c57b2ac17e871b63364d0c229d357220fbc83971a5576ca2'
            continue
        assert path.is_relative_to(R.resolve()), path
        relative = str(path.relative_to(R.resolve()))
        assert digest(git('show', identity['head']+':'+relative)) == row['sha256'], relative
        primary_inputs.append({'path': relative, 'sha256': row['sha256'], 'actual_head_blob_verified': True})
    assert len(primary_inputs) == 5
    assert {row['path'] for row in primary_inputs} == {
        'chicago/4d/renderers/web/js/'+name for name in
        ('tree-model.js','tree-instances.js','front-yards.js','tree-phenology.js','season.js')}
    assert digest(raw_output.read_bytes()) == digest(raw_bytes)
    files['raw_review'] = {'path': str(raw_output), 'sha256': digest(raw_bytes)}
    # Recheck the already retained files before publishing a new immutable result.
    for row in files.values():
        assert digest(Path(row['path']).read_bytes()) == row['sha256']
    receipt = {
        'schema': 'living-flora-final-clipped-state-qualification/v1', 'complete': True,
        'time_utc': utc(), 'started_utc': started, **identity,
        'wrapper': files['wrapper'], 'executed_wrapper': executed_wrapper,
        'source_guard_helper': source_helper, 'primary_inputs': primary_inputs,
        'original_harness': {'path': str(ORIGINAL), 'sha256': ORIGINAL_SHA},
        'historical_receipt_not_inherited': {'path': str(OLD_RECEIPT), 'sha256': OLD_RECEIPT_SHA},
        'files': files, 'exit_code': result.returncode,
        'coverage': {'template_contexts': 96, 'habits': ['arborvitae','column','globe','standard'],
                     'seeds': [1,3866,98765], 'all_lod_coarse_close_paths': True,
                     'all4_evergreen_seasons': True, 'explicit_deciduous_winter': True,
                     'dead_snag_and_log': True, 'stable_partial_cover': True,
                     'no_foliage_coloured_opaque_wood': True, 'overlapping_snapshot_disposal': True,
                     'fire_lod_cull_reset_all3_tiers': True, 'full_upload_release': True},
        'limitations': raw['limitations'], 'browser_launched': False, 'native_gate_claimed': False,
        'render_or_frame_time_qualification_claimed': False, 'old_receipt_pass_inherited': False,
    }
    assert wrapper_path.read_bytes() == wrapper_bytes, 'Wrapper changed before publication'
    assert SOURCE.read_bytes() == source_before and git('rev-parse', 'HEAD').decode().strip() == identity['head']
    final = retain(output, json_bytes(receipt))
    print(json.dumps(final, sort_keys=True))


if __name__ == '__main__':
    main()
