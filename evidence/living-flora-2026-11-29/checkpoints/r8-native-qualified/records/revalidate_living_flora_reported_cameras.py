"""One-use source revalidation for preserved reported-shrub cameras; import is inert.

Execute only on actual final Hout after its strict final-source proof exists.
This copies no diagnostic images and runs no browser, publisher or geometry solver.
The only accepted old-input changes are the precise 2021 doors replacement,
the exact T-3867 checkpoint-only front-yard source transformation, and unrelated
manifest entries. Changed target geometry/support requires a new camera solve.
"""
import argparse
import base64
import copy
import datetime
import hashlib
import json
import re
import sys
import time
import traceback
from pathlib import Path

W = Path('/workspace/work')
R = W/'living-flora'
A = R/'chicago/4d'
SOURCE = W/'living-flora-final-source.json'
BASE_HEAD = '79c238dca750617a1d262f6354346f6c4f2f165d'
BASE_TREE = '68b4d47bc2037c5c136230c8d5c365d8c5dab7c6'
PLAN_SHA = '50dc0b533f2f5cea9d9e7dfa74dfd84f451800adda813a5159fd736d88811533'
PROOF_SHA = '08665b9ed80ac55a8751900646b11d6b03e0af06cb3aa8abaccea237fe00dc5d'
SOLVER_SHA = 'a771a1f7bedb1a4a6421828b2490f040dc31a4f0b0fff4b551080b2b4abbb24f'
FRONT = 'chicago/4d/data/front_yards/1904.json'
MANIFEST = 'chicago/4d/assets/manifest.web.json'
YARDS_JS = 'chicago/4d/renderers/web/js/front-yards.js'
NEW_YARDS_SHA = '3fe30f85104a97a5a3a9527c4acdb5bf6580af984468bb32b2f4e5b3d0f92fe5'
NEW_YARDS_BLOB = '3cde80fbc7db9609bb43a80cc72797c30bf68d3d'
FINAL_MODEL_SHA = 'dcc4f79b1770d5ac91be7d63a58777c0fa27b90bfac7e316973d6d7f249ee483'
OLD_DOORS = [[2.82, 7.56]]
NEW_DOORS = [[1.93, 8.64], [3.04, 8.62]]
STRUCTURES = ('pullman_house_1729_prairie', 'pullman_house_1729_prairie_conservatory',
              'pullman_house_1729_prairie_ranges', 'marsh_house_1824_prairie',
              'marsh_house_1824_prairie_coach_house')
WEB_PINS = {
    'pullman_house_1729_prairie__as_mapped_1904.glb':
        '7c789f2fdef6c9de8b1893560e7ebd6d48eb1adb877bdba53b18f1217882f0d1',
    'pullman_house_1729_prairie_conservatory__as_standing_1904.glb':
        '67db969875fdb0412b50b757397c4aca4abfb3cccb1adfeee52493a8327d0184',
    'pullman_house_1729_prairie_ranges__draft_1904.glb':
        '56f9d5b96a5b0250cf85e492109a77a0972617c6f861f090e09020f3ec82b2e8'}
CHECKPOINT_EDITS = (
    ('  const build = (wantMode, wantDetail, date = current.date) => {',
     '  // T-3867: `grow` is the yield one build takes; a Season chosen in town hands its own.\n'
     '  const build = (wantMode, wantDetail, date = current.date, grow = checkpoint) => {'),
    ('        const pause = checkpoint(); if (pause) await pause;\n'
     '        const candidate = await grown.build({ ...mats, checkpoint,',
     '        const pause = grow(); if (pause) await pause;\n'
     '        const candidate = await grown.build({ ...mats, checkpoint: grow,'),
    ('  out.setSeason = async (m, { date = current.date } = {}) => {',
     '  out.setSeason = async (m, { date = current.date, checkpoint: grow = checkpoint } = {}) => {'),
    ('    await build(want, current.detail, date);',
     '    await build(want, current.detail, date, grow);'))
OBS = W/'living-flora-r8-remote-dev-observation-20261130T011929Z'
WITNESSES = (
    (OBS/'reported-target-source-facts.json',
     '3b456a76f765534183478d105fb986332e085963431fbb70df7266bbefac4951'),
    (OBS/'selected-control-web-input-facts.json',
     'f1c2d96f505ea5f4d04cee8cda9287ef0ec90089b90452b3557b263ee02e6fc9'),
    (W/'living-flora-r6-remote-dev-comparison-before-native.json',
     'a569fd3b8b27ab968b5b3bef5ffde3425234b29848cd55d89a7f0cf5bfd3b548'))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def ref(path):
    return {'path': str(Path(path).resolve(strict=True)), 'sha256': digest(path)}


def embedded(path, expected=None):
    raw = Path(path).read_bytes()
    assert expected is None or sha(raw) == expected, ('Dependency changed', str(path))
    return {**ref(path), 'bytes': len(raw), 'encoding': 'base64',
            'content': base64.b64encode(raw).decode('ascii')}


def json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False)+'\n').encode()


def write_new(path, raw):
    with Path(path).open('xb') as stream:
        stream.write(raw)


def tree_entries(git, tree):
    entries = {}
    for item in git('ls-tree', '-rz', tree, 'chicago/4d/').split(b'\0'):
        if not item:
            continue
        meta, name = item.split(b'\t', 1)
        mode, kind, oid = meta.decode().split()
        assert kind == 'blob', ('Unsupported tracked entry', name.decode())
        entries[name.decode()] = {'mode': mode, 'oid': oid}
    return entries


def derive(auth, baseline_path, git):
    """Read immutable old blobs and exact actual final blobs; never write source."""
    baseline_path = Path(baseline_path).resolve(strict=True)
    assert baseline_path.is_relative_to(W) and not baseline_path.is_relative_to(R)
    original = embedded(baseline_path, PLAN_SHA)
    plan = json.loads(base64.b64decode(original['content']))
    assert plan['schema'] == 'living-flora-reported-shrub-camera-plan/v1'
    assert plan['source_head'] == BASE_HEAD and plan['source_tree'] == BASE_TREE
    assert git('rev-parse', BASE_HEAD+'^{tree}').decode().strip() == BASE_TREE
    baseline_proof = embedded(plan['static_geometry_proof']['path'], PROOF_SHA)
    baseline_solver = embedded(plan['static_geometry_helper']['path'], SOLVER_SHA)
    assert plan['static_geometry_proof']['sha256'] == PROOF_SHA
    assert plan['static_geometry_helper']['sha256'] == SOLVER_SHA
    old_proof = json.loads(base64.b64decode(baseline_proof['content']))
    assert old_proof['source_tree'] == BASE_TREE
    assert old_proof['source_inputs'] == plan['source_inputs']
    assert old_proof['actual_asset_inputs'] == plan['actual_asset_inputs']
    assert old_proof['browser_or_renderer_run'] is False
    assert old_proof['qualification_claimed'] is False
    assert plan['visual_pass_claimed'] is False and plan['qualification_claimed'] is False
    witnesses = [embedded(path, expected) for path, expected in WITNESSES]
    old_entries, new_entries = tree_entries(git, BASE_TREE), tree_entries(git, auth['tree'])
    bindings, old_documents, current_documents = {}, {}, {}

    def current(name, old_equal=False):
        assert name in old_entries and name in new_entries, ('Tracked input missing', name)
        assert old_entries[name]['mode'] == new_entries[name]['mode'] == '100644', name
        raw = (R/name).read_bytes()
        final_raw = git('show', auth['head']+':'+name)
        assert raw == final_raw, ('Final worktree differs from committed blob', name)
        row = {'path': name, 'sha256': sha(raw)}
        assert name not in bindings or bindings[name] == row
        bindings[name] = row
        if old_equal:
            assert old_entries[name] == new_entries[name], ('Camera input changed', name)
            assert raw == git('show', BASE_TREE+':'+name), name
        return raw

    for row in plan['source_inputs']:
        old = git('show', BASE_TREE+':'+row['path'])
        assert sha(old) == row['sha256'], ('Original source witness mismatch', row['path'])
        raw = current(row['path'], old_equal=row['path'] not in (FRONT, MANIFEST, YARDS_JS))
        if row['path'] in (FRONT, MANIFEST):
            old_documents[row['path']], current_documents[row['path']] = json.loads(old), json.loads(raw)
        elif row['path'] == YARDS_JS:
            transformed = old.decode()
            for before, after in CHECKPOINT_EDITS:
                assert transformed.count(before) == 1, ('Checkpoint witness ambiguous', before)
                transformed = transformed.replace(before, after, 1)
            assert transformed.encode() == raw, 'Only the exact approved checkpoint-only transformation is allowed'
            assert sha(raw) == NEW_YARDS_SHA and new_entries[YARDS_JS]['oid'] == NEW_YARDS_BLOB
            old_documents[YARDS_JS], current_documents[YARDS_JS] = old.decode(), raw.decode()

    old_front, final_front = old_documents[FRONT], current_documents[FRONT]
    expected_front = copy.deepcopy(old_front)
    parcel = [lot for lot in expected_front['lots'] if lot['parcel'] == 'prairie_2021']
    assert len(parcel) == 1 and parcel[0]['doors'] == OLD_DOORS
    parcel[0]['doors'] = NEW_DOORS
    assert final_front == expected_front, 'Only the exact prairie_2021.doors replacement is allowed'
    assert [lot['parcel'] for lot in old_front['lots']] == [lot['parcel'] for lot in final_front['lots']]
    for target in ('prairie_1824', 'prairie_1729'):
        assert [lot for lot in old_front['lots'] if lot['parcel'] == target] == [
            lot for lot in final_front['lots'] if lot['parcel'] == target]

    old_manifest, final_manifest = old_documents[MANIFEST], current_documents[MANIFEST]
    selected_assets = []
    for sid in STRUCTURES:
        current('chicago/4d/data/structures/'+sid+'.json', old_equal=True)
        side_name = 'chicago/4d/data/sidecars/1904/'+sid+'.json'
        sidecar = json.loads(current(side_name, old_equal=True))
        assert sidecar['id'] == sid and sidecar['asset'].startswith('gltf/')
        asset = sidecar['asset'].removeprefix('gltf/')
        assert '/' not in asset and asset.endswith('.glb')
        assert old_manifest['masters'][asset] == final_manifest['masters'][asset], sid
        master_name, web_name = ('chicago/4d/assets/'+lane+'/'+asset for lane in ('gltf', 'web'))
        master, web = current(master_name, old_equal=True), current(web_name, old_equal=True)
        assert sha(master) == old_manifest['masters'][asset], sid
        if asset in WEB_PINS:
            assert sha(web) == WEB_PINS[asset], asset
        selected_assets.append({'structure': sid, 'master': bindings[master_name], 'web': bindings[web_name],
                                'sidecar': bindings[side_name]})
    assert set(WEB_PINS) <= {Path(row['web']['path']).name for row in selected_assets}
    for row in plan['actual_asset_inputs']:
        name = str(Path(row['path']).relative_to(R))
        assert bindings[name]['sha256'] == row['sha256'] and (R/name).stat().st_size == row['bytes']

    # All terrain paths and bytes stay exact; no locality assumption hides a change.
    prefix = 'chicago/4d/data/terrain/'
    terrain_names = sorted(name for name in old_entries if name.startswith(prefix))
    assert terrain_names and terrain_names == sorted(name for name in new_entries if name.startswith(prefix))
    for name in terrain_names:
        current(name, old_equal=True)
    for name in ('chicago/4d/data/datum.json', 'chicago/4d/data/street_surfaces/1904.json',
                 'chicago/4d/data/street_section/1904.json',
                 *('chicago/4d/renderers/web/js/'+module+'.js' for module in (
                     'terrain', 'street-grid', 'road-triangle-height', 'pedestrian-ground',
                     'coast-extension', 'terrain-apron', 'walker'))):
        current(name, old_equal=True)
    main_name = 'chicago/4d/renderers/web/js/main.js'
    main = current(main_name).decode()
    old_main = git('show', BASE_TREE+':'+main_name).decode()
    wiring = r'  const frontYards = await createFrontYards\(\{[\s\S]*?\n  \}\);'
    old_wiring, final_wiring = re.findall(wiring, old_main), re.findall(wiring, main)
    assert len(old_wiring) == len(final_wiring) == 1 and old_wiring == final_wiring
    assert 'levelAt: streetGrid.offsetAt ?? null' in final_wiring[0]
    scene_name = 'chicago/4d/data/scenes/1904.json'
    scene = json.loads(current(scene_name))
    old_scene = json.loads(git('show', BASE_TREE+':'+scene_name))
    assert scene['terrain_epoch'] == old_scene['terrain_epoch'] == 'e1871_postfire'
    assert scene['target_date'] == old_scene['target_date'] == '1904-07-01'
    # The intended clipped-crown fix is new relative to the old camera proof.
    # Bind that reviewed renderer, without calling its plant mesh unchanged.
    model_name = 'chicago/4d/renderers/web/js/tree-model.js'
    assert sha(current(model_name)) == FINAL_MODEL_SHA

    result = copy.deepcopy(plan)
    result['status'] = 'Actual final source inputs revalidated; preserved static rays only; no rendered view/pass'
    result['source_head'], result['source_tree'] = auth['head'], auth['tree']
    result['source_reference_role'] = 'Actual final source; exact preserved targets/poses with the documented doors/checkpoint-only input witnesses. Fresh final images are independently mandatory.'
    original_order = [row['path'] for row in plan['source_inputs']]
    result['source_inputs'] = [bindings[name] for name in original_order] + [
        bindings[name] for name in sorted(set(bindings)-set(original_order))]
    changeable = {'status', 'prepared_utc', 'source_head', 'source_tree', 'source_reference_role',
                  'source_inputs', 'static_geometry_proof', 'static_geometry_helper'}
    assert {k: v for k, v in result.items() if k not in changeable} == {
        k: v for k, v in plan.items() if k not in changeable}, 'Camera/target/limit mutation'
    lineage = {'baseline_plan': original, 'baseline_geometry_proof': baseline_proof,
               'original_solver': baseline_solver, 'observed_supporting_witnesses': witnesses,
               'old_documents': old_documents, 'actual_documents': current_documents,
               'selected_assets': selected_assets, 'terrain_tracked_paths': terrain_names,
               'actual_source_inputs': result['source_inputs'],
               'actual_tree_entries': {name: new_entries[name] for name in sorted(bindings)},
               'baseline_tree_entries': {name: old_entries[name] for name in sorted(bindings)},
               'checkpoint_edits_exactly_once': [list(pair) for pair in CHECKPOINT_EDITS],
               'exact_new_checkpoint_source_sha256': NEW_YARDS_SHA,
               'exact_new_checkpoint_git_blob': NEW_YARDS_BLOB,
               'actual_clipped_model_sha256': FINAL_MODEL_SHA,
               'front_yards_height_wiring_exact_unchanged': final_wiring[0],
               'old_plant_mesh_unchanged_claimed': False,
               'observation_witnesses_are_context_only_not_acceptance_substitutes': True,
               'front_doors_old': OLD_DOORS, 'front_doors_new': NEW_DOORS}
    return result, lineage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--head', required=True)
    parser.add_argument('--tree', required=True)
    parser.add_argument('--baseline-plan', default=str(W/'living-flora-reported-shrub-camera-plan.json'))
    parser.add_argument('--out-dir', required=True)
    args = parser.parse_args()
    assert re.fullmatch('[0-9a-f]{40}', args.head) and re.fullmatch('[0-9a-f]{40}', args.tree)
    output = Path(args.out_dir)
    assert output.is_absolute() and output.parent.resolve(strict=True).is_relative_to(W)
    output = output.parent.resolve()/output.name
    assert not output.is_relative_to(R) and not output.is_relative_to(W/'chicago-evidence')
    assert not output.exists() and not output.is_symlink(), 'A fresh output directory is required'
    output.mkdir()
    started = time.monotonic()
    created = datetime.datetime.now(datetime.timezone.utc).isoformat()
    helper = Path(__file__).resolve()
    invocation = {'schema': 'living-flora-reported-camera-revalidation-invocation/v1',
                  'complete': False, 'argv': [sys.executable, *sys.argv], 'cwd': str(Path.cwd()),
                  'created_utc': created, 'head': args.head, 'source_tree': args.tree,
                  'helper': ref(helper), 'browser_executed': False, 'visual_pass_claimed': False,
                  'os_exit_status_observed_by_this_helper': False,
                  'external_actual_process_exit0_and_raw_stdout_stderr_required_before_plan_use': True}
    write_new(output/'executed-helper.py', helper.read_bytes())
    log_path = output/'invocation.json'
    write_new(log_path, json_bytes(invocation))
    try:
        from living_flora_source import git, load
        source_before = embedded(SOURCE)
        source_reader_before = embedded(W/'living_flora_source.py')
        folds_before = embedded(W/'vegetation_exact_note_folds.py')
        auth = load()
        assert auth['head'] == args.head and auth['tree'] == args.tree
        assert source_before == embedded(SOURCE)
        plan, lineage = derive(auth, args.baseline_plan, git)
        # Re-read every current input and immutable dependency before the final
        # strict source load, so the whole derivation is bracketed by that guard.
        again, again_lineage = derive(auth, args.baseline_plan, git)
        assert (plan, lineage) == (again, again_lineage), 'Source/proof dependencies moved during revalidation'
        assert load() == auth and embedded(SOURCE) == source_before
        assert embedded(W/'living_flora_source.py') == source_reader_before
        assert embedded(W/'vegetation_exact_note_folds.py') == folds_before
        assert ref(helper) == invocation['helper'] and embedded(SOURCE) == source_before
        invocation.update(complete=True, exit_code=0, seconds=time.monotonic()-started,
                          completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
        log_path.write_bytes(json_bytes(invocation))
        proof_path = output/'camera-input-equivalence-proof.json'
        proof = {'schema': 'living-flora-reported-camera-input-revalidation/v1', 'complete': True,
                 'head': auth['head'], 'source_tree': auth['tree'], 'created_utc': created,
                 'source_proof': {k: source_before[k] for k in ('path', 'sha256')},
                 'retained_source_proof': source_before, 'retained_source_reader': source_reader_before,
                 'retained_source_fold_reader': folds_before,
                 'revalidation_helper': ref(output/'executed-helper.py'),
                 'retained_executed_helper': embedded(output/'executed-helper.py'),
                 'retained_invocation': embedded(log_path), 'baseline_source_head': BASE_HEAD,
                 'baseline_source_tree': BASE_TREE, **lineage,
                 'same_target_poses_and_static_rays': True,
                 'same_target_rows_envelopes_occluders_and_terrain_inputs': True,
                 'only_approved_front_semantic_and_checkpoint_source_changes': True,
                 'new_ray_solve_performed': False, 'browser_or_renderer_run': False,
                 'visual_pass_claimed': False, 'qualification_claimed': False,
                 'published_shared_sheet_equivalence_still_required': True,
                 'fresh_all27_images_and_actual_view_ledgers_still_required': True,
                 'external_actual_process_exit0_and_raw_stdout_stderr_required_before_plan_use': True,
                 'geometry_limits': plan['geometry_limits']}
        write_new(proof_path, json_bytes(proof))
        plan['prepared_utc'] = created
        plan['static_geometry_proof'] = ref(proof_path)
        # Final cases bind the exact retained executed bytes, isolating them
        # from later edits to the proposed helper's original preparation path.
        plan['static_geometry_helper'] = ref(output/'executed-helper.py')
        plan_path = output/'camera-plan.json'
        write_new(plan_path, json_bytes(plan))
        result = {'complete': True, 'exit_code': 0, 'head': auth['head'], 'source_tree': auth['tree'],
                  'source_proof': proof['source_proof'], 'camera_plan': ref(plan_path),
                  'camera_input_proof': ref(proof_path), 'helper': ref(helper),
                  'executed_helper': ref(output/'executed-helper.py'), 'invocation': ref(log_path),
                  'browser_executed': False, 'visual_pass_claimed': False, 'qualification_claimed': False,
                  'os_exit_status_observed_by_this_helper': False,
                  'external_actual_process_exit0_and_raw_stdout_stderr_required_before_plan_use': True}
        write_new(output/'result.json', json_bytes(result))
        print(json.dumps(result), flush=True)
    except BaseException:
        invocation.update(complete=False, exit_code=1, seconds=time.monotonic()-started,
                          traceback=traceback.format_exc(), visual_pass_claimed=False)
        log_path.write_bytes(json_bytes(invocation))
        write_new(output/'negative.json', json_bytes(invocation))
        raise


if __name__ == '__main__':
    main()
