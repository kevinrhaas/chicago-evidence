"""Revalidate preserved K13 rays on an actual final source; importing is inert.

Run only after final Hout/source proof exists. This never renders, publishes,
changes source/index/refs, or asserts a view/pass. Changed geometry or relevant
sidecar inputs require new geometric analysis rather than a relabelled receipt.
"""
import argparse
import copy
import datetime
import hashlib
import json
import re
from pathlib import Path

from living_flora_source import A, R, SOURCE, W, git, load

SCHEMA = 'living-flora-k13-camera-revalidation/v1'
BASELINE_SHA256 = '8b08d59af9df3a8e9550b00da9a6321b1df343df5b95e2a5b88421ece4f63d3f'
STRUCTURE = 'pullman_glasshouse_1800_calumet_pavilion'
SIDECAR = f'chicago/4d/data/sidecars/1904/{STRUCTURE}.json'
ASSET = f'{STRUCTURE}__as_standing_1904.glb'
RELEVANT = ('id', 'phase', 'archetype', 'asset', 'scene', 'target_date',
            'placement', 'footprint', 'attributes.conservatory.value')
COPIED = ('plant_target', 'outdoor_roof_control', 'cameras', 'camera_application',
          'indoor_eye_basis', 'scope', 'visibility_limits')


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def external_file(value):
    path = Path(value)
    assert path.is_absolute(), str(path)
    path = path.resolve(strict=True)
    assert path.is_file() and path.is_relative_to(W) and not path.is_relative_to(R)
    assert not path.is_relative_to(W/'chicago-evidence'), str(path)
    return path


def relevant(document):
    result = {}
    for name in RELEVANT:
        value = document
        for part in name.split('.'):
            value = value[part]
        result[name] = copy.deepcopy(value)
    return result


def derive(auth, baseline_path):
    """Read actual final bytes and the immutable original v2 dependency."""
    baseline_path = external_file(baseline_path)
    assert digest(baseline_path) == BASELINE_SHA256, 'Only preserved source-proven v2 is accepted as the ray baseline'
    baseline = json.loads(baseline_path.read_text())
    old_tree = baseline['source_pin']['candidate_tree']
    assert re.fullmatch(r'[0-9a-f]{40}', old_tree)
    assert baseline['structure_id'] == STRUCTURE and baseline['archetype'] == 'k13_conservatories'
    assert baseline['phase'] == 'as_standing_1904'
    assert baseline['browser_or_gpu_render_performed'] is False and baseline['post_fix_visual_pass_claimed'] is False
    original_sidecar_bytes = git('show', old_tree+':'+SIDECAR)
    assert hashlib.sha256(original_sidecar_bytes).hexdigest() == baseline['sidecar_sha256']
    original_sidecar = json.loads(original_sidecar_bytes)
    assert original_sidecar['placement'] == baseline['placement']
    sidecar_path = R/SIDECAR
    sidecar_bytes = sidecar_path.read_bytes()
    assert sidecar_bytes == git('show', auth['head']+':'+SIDECAR), 'Actual final sidecar must be its final committed blob'
    sidecar = json.loads(sidecar_bytes)
    assert relevant(sidecar) == relevant(original_sidecar), 'K13 camera-relevant sidecar inputs changed; derive and inspect new rays'
    assert sidecar['asset'] == 'gltf/'+ASSET and sidecar['id'] == STRUCTURE
    master = A/'assets/gltf'/ASSET
    web = A/'assets/web'/ASSET
    assert Path(baseline['master']['path']) == master and Path(baseline['web']['path']) == web
    assert digest(master) == baseline['master']['sha256'], 'K13 master geometry changed; new mathematical camera analysis required'
    assert digest(web) == baseline['web']['sha256'], 'K13 web geometry/transforms changed; new mathematical camera analysis required'
    source_sha = digest(SOURCE)
    source_document = json.loads(SOURCE.read_text())
    assert source_document['head'] == auth['head'] and source_document['tree'] == auth['tree']
    helper = Path(__file__).resolve()
    result = {
        'schema': SCHEMA, 'version': 3, 'complete': True,
        'head': auth['head'], 'source_tree': auth['tree'],
        'source_proof': {'path': str(SOURCE), 'sha256': source_sha},
        'baseline_proof': {'path': str(baseline_path), 'sha256': BASELINE_SHA256,
                           'source_tree': old_tree,
                           'head_before_commit': baseline['source_pin']['head_before_commit']},
        'revalidation_helper': {'path': str(helper), 'sha256': digest(helper)},
        'structure_id': STRUCTURE, 'phase': sidecar['phase'], 'archetype': sidecar['archetype'],
        'sidecar': {'path': str(sidecar_path), 'source': SIDECAR, 'sha256': digest(sidecar_path),
                    'baseline_source_tree': old_tree, 'baseline_sha256': baseline['sidecar_sha256'],
                    'compared_fields': list(RELEVANT), 'relevant_inputs': relevant(sidecar)},
        'master': {'path': str(master), 'source': str(master.relative_to(R)), 'sha256': digest(master)},
        'web': {'path': str(web), 'source': str(web.relative_to(R)), 'sha256': digest(web)},
        **{key: copy.deepcopy(baseline[key]) for key in COPIED},
        'geometry_unchanged': True, 'relevant_sidecar_inputs_unchanged': True,
        'camera_rays_copied_unchanged': True, 'runtime_placement_must_be_measured': True,
        'browser_or_gpu_render_performed': False, 'visual_pass_claimed': False,
        'publication_qualified': False,
        'method': 'Revalidate exact current master/web bytes and final committed relevant sidecar inputs against preserved source-proven v2; copy its rays unchanged. Runtime building matrix and fresh final images remain mandatory.'
    }
    assert digest(baseline_path) == BASELINE_SHA256 and digest(SOURCE) == source_sha
    return result


def verify_revalidation(path, auth):
    """Verify v3 and its complete v2/geometry/source/helper chain without rendering."""
    path = external_file(path)
    receipt = json.loads(path.read_text())
    assert receipt['schema'] == SCHEMA and receipt['version'] == 3 and receipt['complete'] is True
    expected = derive(auth, receipt['baseline_proof']['path'])
    for key, value in expected.items():
        assert receipt[key] == value, ('K13 revalidation dependency mismatch', key)
    when = datetime.datetime.fromisoformat(receipt['created_utc'].replace('Z', '+00:00'))
    assert when.tzinfo is not None
    return receipt


def dependencies(receipt):
    return [{key: receipt[name][key] for key in ('path', 'sha256')}
            for name in ('baseline_proof', 'revalidation_helper')]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--head', required=True)
    parser.add_argument('--tree', required=True)
    parser.add_argument('--baseline-proof', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    assert re.fullmatch(r'[0-9a-f]{40}', args.head) and re.fullmatch(r'[0-9a-f]{40}', args.tree)
    out = Path(args.out)
    assert out.is_absolute() and out.parent.resolve().is_relative_to(W)
    assert not out.is_relative_to(R) and not out.is_relative_to(W/'chicago-evidence')
    assert not out.exists() and not out.is_symlink(), 'Fresh v3 output required; never relabel or overwrite v2'
    auth = load()
    assert auth['head'] == args.head and auth['tree'] == args.tree, 'Actual final source pins required'
    receipt = derive(auth, args.baseline_proof)
    receipt['created_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    assert load() == auth
    # Recheck all dependencies immediately before recording this new receipt.
    assert derive(auth, args.baseline_proof) == {k: v for k, v in receipt.items() if k != 'created_utc'}
    with out.open('x') as stream:
        json.dump(receipt, stream, indent=2); stream.write('\n')
    print(json.dumps({'path': str(out), 'sha256': digest(out), 'head': auth['head'], 'source_tree': auth['tree'],
                      'revalidation_complete': True, 'visual_pass_claimed': False, 'browser_executed': False}), flush=True)


if __name__ == '__main__':
    main()
