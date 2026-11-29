"""Inert, read-only receipt validation shared by merge/evidence consumers.

No import-time work, Git, network, subprocess, qualifier/checker invocation or
output writes. The caller supplies its already guarded current source identity.
Human image acceptance is an exact ledger attestation, never a pixel assertion.
"""
import datetime
import hashlib
import json
import math
import os
import re
import stat
from pathlib import Path

W = Path('/workspace/work')
R = W/'living-flora'
DEFAULT_RECEIPT = W/'living-flora-reported-shrub-qualification.json'
DEFAULT_SOURCE_PIN = W/'living-flora-final-source.json'
PARTS = {'cunningham-full', 'cunningham-balanced', 'cunningham-light', 'shape-controls'}
SEASONS = ('spring', 'summer', 'fall', 'winter')
TIERS = ('full', 'balanced', 'light')
EXPECTED = {f'cunningham-{i}-{tier}-{season}' for i in (0, 1) for tier in TIERS for season in SEASONS} | {
    'quartet-full-summer', 'quartet-light-summer', 'standard-full-summer'}
DATES = {'spring': '1904-04-15', 'summer': '1904-07-01', 'fall': '1904-10-15', 'winter': '1904-02-15'}
SHA = re.compile(r'[0-9a-f]{64}')


def _digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def _snapshot_inventory(root):
    """Rehash the stock snapshot path/type/mode/bytes/Merkle contract, read-only."""
    rows = {}

    def visit(relative):
        path = root if relative == '.' else root/relative
        before = path.lstat()
        mode = format(stat.S_IMODE(before.st_mode), '04o')
        if stat.S_ISREG(before.st_mode):
            rows[relative] = {'type': 'file', 'mode': mode, 'bytes': before.st_size, 'sha256': _digest(path)}
            after = path.lstat()
            assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_mode) == (
                after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_mode)
        elif stat.S_ISLNK(before.st_mode):
            text = os.readlink(path)
            assert text and not Path(text).is_absolute() and '\0' not in text
            lexical = Path(os.path.normpath(str(path.parent/text)))
            resolved = path.resolve()
            assert lexical.is_relative_to(root) and resolved.is_relative_to(root)
            rows[relative] = {'type': 'symlink', 'mode': mode, 'bytes': len(os.fsencode(text)),
                              'sha256': hashlib.sha256(os.fsencode(text)).hexdigest(), 'target': text,
                              'resolved_relative_target': resolved.relative_to(root).as_posix()}
        else:
            assert stat.S_ISDIR(before.st_mode), path
            children = sorted(os.scandir(path), key=lambda entry: os.fsencode(entry.name))
            child_rows = []
            for child in children:
                name = child.name if relative == '.' else relative+'/'+child.name
                visit(name)
                child_rows.append({'name': child.name, **rows[name]})
            assert sorted(os.listdir(path), key=os.fsencode) == [entry.name for entry in children]
            data = json.dumps(child_rows, sort_keys=True, ensure_ascii=True, separators=(',', ':')).encode()
            rows[relative] = {'type': 'directory', 'mode': mode, 'bytes': 0, 'sha256': hashlib.sha256(data).hexdigest()}

    visit('.')
    return dict(sorted(rows.items()))


def verify_reported_shrubs(source, receipt_path=None, *, source_pin_path=None):
    """Require the exact FINAL27 + fresh96 chain; return separated file registries.

    ``dependencies`` contains only external evidence/helper files. Application
    inputs and frozen publication payloads are returned as provenance bindings,
    never as an exemption to an evidence packager's artifact path policy.
    """
    groups = {key: {} for key in ('dependencies', 'images', 'view_ledgers', 'source_bindings', 'snapshot_bindings')}
    snapshot_root = None

    def final_tmp(path):
        return (path.is_relative_to('/tmp') and len(path.relative_to('/tmp').parts) >= 2
                and re.fullmatch(r'living-flora-reported-shrub-final-[A-Za-z0-9_-]+', path.relative_to('/tmp').parts[0]))

    def bind(row, category=None):
        assert isinstance(row, dict) and SHA.fullmatch(row['sha256']), row
        path = Path(row['path']).resolve(strict=True)
        assert str(path) == row['path'] and path.is_file(), row
        if path.is_relative_to(R):
            actual = 'source_bindings'
        elif snapshot_root is not None and path.is_relative_to(snapshot_root):
            actual = 'snapshot_bindings'
        else:
            assert path.is_relative_to(W) or final_tmp(path), path
            actual = category or 'dependencies'
            assert actual in ('dependencies', 'images', 'view_ledgers')
        assert category is None or category == actual, (path, category, actual)
        assert _digest(path) == row['sha256'], path
        clean = {'path': str(path), 'sha256': row['sha256']}
        prior = groups[actual].get(str(path))
        assert prior is None or prior == clean, path
        groups[actual][str(path)] = clean
        return path

    def current_ref(path):
        path = Path(path)
        path = (path if path.is_absolute() else W/path).resolve(strict=True)
        return {'path': str(path), 'sha256': _digest(path)}

    def read(row):
        return json.loads(bind(row).read_text())

    def identities(document, *, tree_key='source_tree', pr=True, branch=True):
        assert document['head'] == source['head'] and document[tree_key] == source['tree']
        if pr:
            assert document['pr'] == source['pr']
        if branch:
            assert document['branch'] == source['branch']

    verifier_ref = current_ref(__file__)
    bind(verifier_ref)
    pin_ref = current_ref(source_pin_path or DEFAULT_SOURCE_PIN)
    pin_document = read(pin_ref)
    # source.load() adds independently derived manual/final lineage fields.
    # The raw source pin remains the exact receipt binding, including its SHA.
    derived = {'manual_head', 'manual_tree', 'manual_counts', 'final_counts',
               'manual_to_final_official_folds', 'manual_to_final_canonical_refresh'}
    assert all(source.get(key) == value for key, value in pin_document.items() if key not in derived), \
        'Supplied source pin is not the current guarded identity'
    for key in ('head', 'tree', 'pr', 'branch', 'base', 'source_sha256'):
        assert pin_document[key] == source[key]
    receipt_ref = current_ref(receipt_path or source.get('reported_shrub_qualification') or DEFAULT_RECEIPT)
    q = read(receipt_ref)
    assert q['schema'] == 'living-flora-reported-shrub-qualification/v1' and q['complete'] is True
    identities(q)
    assert q['source_proof'] == pin_ref
    assert q['image_count'] == q['viewed_image_count'] == len(q['images']) == 27
    assert q['all_images_actually_viewed'] is True and q['diagnostic_images_reused'] is False
    assert q['main138_protocol_unchanged'] is True and q['original_release_checks_replaced'] is False
    assert q['performance_claim'] is False
    for flag in ('cunningham_all2_rows_all4seasons_all3tiers', 'close_walking_view',
                 'quartet_full_light_street_views', 'standard_full_near_view',
                 'quartet_visible_examples_readable_existing_occlusions_recorded',
                 'actual_source_plant_and_material_routes', 'same_root_soil_and_camera_positions',
                 'generic_core_fire_lod_reset_and_disposal', 'programs_and_LOD_quiet',
                 'zero_real_errors_original_picture_drain'):
        assert q['coverage'][flag] is True, flag
    protocol, camera = read(q['interface']), read(q['camera_plan'])
    assert protocol['schema'] == 'living-flora-reported-shrub-protocol/v1'
    assert camera['schema'] == 'living-flora-reported-shrub-camera-plan/v1'
    assert set(protocol['modes']['FINAL']['images']) == EXPECTED
    assert protocol['modes']['FINAL']['no_diagnostic_reuse'] is True
    assert q['qualifier'] == protocol['qualifier']
    bind(q['qualifier'])
    assert {r['path']: r for r in q['helpers']} == {
        r['path']: r for r in (protocol['capture_helper'], protocol['driver'])}
    for row in q['helpers']:
        bind(row)
    main138 = {'path': str(W/'living-flora-review.mjs'),
               'sha256': 'a73f683c43cae11f58bd3d3ee7357df8d49395b40d78ac15517166f9d6ba2c2d'}
    bind(main138)

    snapshot = read(q['snapshot_receipt'])
    assert snapshot['complete'] is True
    identities(snapshot, branch=False)
    assert snapshot['source_proof_sha256'] == pin_ref['sha256']
    assert snapshot['copy_is_independent_of_future_publishes'] is True
    assert snapshot['no_mutable_source_or_app_inodes_shared'] is True
    snapshot_root = Path(snapshot['path']).resolve(strict=True)
    assert snapshot_root.is_dir() and snapshot_root.parent == Path('/tmp')
    assert snapshot_root.name.startswith('living-flora-') and 'published' in snapshot_root.name
    assert snapshot_root != Path('/tmp/living-flora-published')
    actual_inventory = _snapshot_inventory(snapshot_root)
    assert actual_inventory == snapshot['entries']
    assert actual_inventory['.']['sha256'] == snapshot['publication_merkle_sha256']
    index = read(q['index'])
    assert index['schema'] == 'living-flora-reported-shrub-case-index/v1' and index['mode'] == 'FINAL'
    identities(index, pr=False, branch=False)
    assert index['source_proof'] == pin_ref
    assert len(index['parts']) == len(q['parts']) == 4
    indexed = {p['part']: p for p in index['parts']}
    assert set(indexed) == PARTS and {p['part'] for p in q['parts']} == PARTS
    aggregate = {im['id']: im for im in q['images']}
    assert len(aggregate) == 27 and set(aggregate) == EXPECTED
    seen, poses, roots = set(), {}, {}
    camera_refs = [camera['static_geometry_proof'], camera['static_geometry_helper']]
    camera_refs += [{'path': row['path'], 'sha256': row['sha256']} for row in camera['actual_asset_inputs']]
    assert {r['path']: r for r in q['camera_proof_dependencies']} == {r['path']: r for r in camera_refs}
    for row in camera_refs:
        bind(row)

    for part in q['parts']:
        name = part['part']
        for key in ('invocation', 'report', 'view_ledger'):
            assert part[key] == indexed[name][key]
        inv, report = read(part['invocation']), read(part['report'])
        assert inv['schema'] == 'living-flora-reported-shrub-invocation/v1'
        assert inv['complete'] is True and inv['passed'] is True and inv['exit_code'] == 0
        assert inv['timed_out'] is False and inv['cap_seconds'] == 590
        assert inv['guard_error'] is None and inv['helper_unchanged'] and inv['driver_unchanged']
        assert report['schema'] == 'living-flora-reported-shrub-capture/v1' and report['complete'] is True
        for doc in (inv, report):
            identities(doc, pr=False, branch=False)
            assert doc['mode'] == 'FINAL' and doc['part'] == name
        assert report['committed_head_tree'] == source['tree']
        assert report['diagnostic_only'] is False and report['head_is_dirty_candidate'] is False
        assert report['release_qualification'] is False and report['boot_ready_early_hold'] is True
        assert inv['helper'] == report['helper'] == part['helper'] == protocol['capture_helper']
        assert inv['driver'] == part['driver'] == protocol['driver']
        assert inv['report'] == part['report'] and inv['log'] == part['log']
        assert inv['binding'] == report['binding'] == part['binding']
        for row in (inv['helper'], inv['driver'], inv['log'], inv['guard_before'], inv['guard_after']):
            bind(row)
        assert part['source_guard_before'] == inv['guard_before'] and part['source_guard_after'] == inv['guard_after']
        binding = read(inv['binding'])
        assert binding['schema'] == 'living-flora-reported-shrub-source-binding/v1'
        identities(binding, pr=False, branch=False)
        assert binding['mode'] == 'FINAL' and binding['part'] == name and binding['publisher_receipt'] is None
        assert binding['source_proof'] == pin_ref and binding['committed_head_tree'] == source['tree']
        for key in ('snapshot_receipt', 'camera_plan', 'interface'):
            assert binding[key] == q[key]
        assert Path(binding['site']).resolve() == snapshot_root
        assert (snapshot_root.stat().st_dev, snapshot_root.stat().st_ino) == (binding['site_device'], binding['site_inode'])
        for row in binding['input_refs']:
            bind(row)
        for row in binding['bindings']:
            src = R/row['source']
            assert src.resolve().is_relative_to(R) and '..' not in Path(row['source']).parts
            bind({'path': str(src), 'sha256': row['source_sha256']}, 'source_bindings')
            if row.get('published'):
                pub = snapshot_root/row['published']
                bind({'path': str(pub), 'sha256': row['published_sha256']}, 'snapshot_bindings')
                assert (pub.read_bytes() == src.read_bytes() if row['comparison'] == 'bytes'
                        else json.loads(pub.read_text()) == json.loads(src.read_text()))
        inventory = read(binding['publication_inventory'])
        assert inventory == snapshot['entries'] and inventory['.']['sha256'] == snapshot['publication_merkle_sha256']
        for row in binding['asset_bindings']:
            bind(row['master'], 'source_bindings')
            bind(row['derivative'], 'source_bindings')
            bind(row['published'], 'snapshot_bindings')
            assert Path(row['published']['path']) == snapshot_root/'data/gltf'/row['name']
            assert row['comparison'] in ('bytes', 'original shared-sheet checker equivalence')
            if row['comparison'] == 'bytes':
                assert row['derivative']['sha256'] == row['published']['sha256']
            for sheet in row['external_sheets']:
                assert Path(sheet['path']).is_relative_to(snapshot_root/'data/gltf/sheets')
                bind(sheet, 'snapshot_bindings')
        for guard in (report['guard_before'], report['guard_after'], read(inv['guard_before']), read(inv['guard_after'])):
            identities(guard, pr=False, branch=False)
            assert guard['mode'] == 'FINAL' and guard['source_and_publication_unchanged'] is True
            assert guard['camera_source_inputs_and_assets_verified'] is True
            assert guard['published_geometry_original_sheet_check_passed'] is True
            checked = guard['stock_sheet_check']
            assert checked['original_read_only_check'] is True and checked['exit_code'] == 0
            bind(checked['helper'], 'source_bindings')
            assert checked['command'] == ['/workspace/work/node22/bin/node',
                str(R/'chicago/4d/tools/share_glb_sheets.mjs'), str(snapshot_root), '--check']
            assert checked['stdout'].startswith('shared sheets (data/gltf): ')
            for stream in ('stdout', 'stderr'):
                assert hashlib.sha256(checked[stream].encode()).hexdigest() == checked[stream+'_sha256']
        picture = report['original_picture_helpers']
        bind({'path': picture['path'], 'sha256': picture['sha256']}, 'source_bindings')
        assert picture['verbatim'] is True and picture['cap_ms'] == 60000 and picture['quiet_ms'] == 3000
        assert report['picture_teardown']['settled'] is True
        assert not report['page_errors'] and not report['shader_errors'] and not report['picture_errors']
        assert not any(r['required'] for r in report['failed_responses'] + report['failed_requests'])
        assert all(r['error'] == 'net::ERR_ABORTED' for r in report['canceled_requests'])
        ledger_path = bind(part['view_ledger'], 'view_ledgers')
        entries = [json.loads(line) for line in ledger_path.read_text().splitlines() if line.strip()]
        ledger = {r['image_path']: r for r in entries}
        rows = {row['id']: row for row in report['rows']}
        expected_part = ({f'cunningham-{i}-{name.split("-", 1)[1]}-{s}' for i in (0, 1) for s in SEASONS}
                         if name != 'shape-controls' else EXPECTED - {x for x in EXPECTED if x.startswith('cunningham-')})
        assert len(rows) == len(report['rows']) == len(report['images']) == len(entries) == len(ledger)
        assert set(rows) == set(report['expected_image_ids']) == expected_part
        for image in report['images']:
            identity = image['id']
            assert identity in expected_part and identity not in seen
            seen.add(identity)
            path = bind(image, 'images')
            assert final_tmp(path) and path.parent.name == name and path.name == identity+'.jpg'
            im = aggregate[identity]
            assert all(im[key] == image[key] for key in ('id', 'path', 'sha256', 'observed_date'))
            assert im['part'] == name and im['view_ledger'] == part['view_ledger']
            entry = ledger[str(path)]
            assert im['review'] == entry and entry['image_sha256'] == image['sha256']
            assert entry['actually_opened'] is True and entry['acceptable'] is True
            assert entry['reviewer'].strip() and entry['observations'].strip()
            assert datetime.datetime.fromisoformat(entry['viewed_utc'].replace('Z', '+00:00')).tzinfo is not None
            row = rows[identity]
            assert row['date'] == image['observed_date'] == DATES[row['season']]
            assert row['tier'] in TIERS and row['quiet']['front_distance_plan_stable'] is True
            quiet = row['quiet']
            # Only the documented cumulative renderer-entry counter is not
            # placement state. Keep its raw values/presence/delta and compare
            # every other stat; do not trust a pre-normalized receipt alone.
            before_stats, after_stats = quiet['stats_before'], quiet['stats_after']
            placement_before = json.loads(json.dumps(before_stats))
            placement_after = json.loads(json.dumps(after_stats))
            for placement in (placement_before, placement_after):
                if 'grown' in placement:
                    placement['grown'].pop('saved', None)
            assert quiet['placement_stats_before'] == placement_before
            assert quiet['placement_stats_after'] == placement_after
            assert placement_before == placement_after
            before_grown, after_grown = before_stats.get('grown', {}), after_stats.get('grown', {})
            saved_before, saved_after = before_grown.get('saved'), after_grown.get('saved')
            counter = quiet['cumulative_saved_entries']
            assert counter['before'] == saved_before and counter['after'] == saved_after
            assert counter['delta'] == (saved_after or 0) - (saved_before or 0)
            before_present, after_present = 'saved' in before_grown, 'saved' in after_grown
            raw_changes = []
            if before_present != after_present or saved_before != saved_after:
                change = {'path': 'grown.saved', 'before_present': before_present, 'after_present': after_present}
                if before_present:
                    change['before'] = saved_before
                if after_present:
                    change['after'] = saved_after
                raw_changes.append(change)
            assert quiet['raw_stats_changes'] == raw_changes
            # Baseline is recorded after a quiet real draw. The only slot
            # fields excluded from equality describe released CPU color arrays;
            # every retained non-green-wood probe is still checked below.
            plans = [[{k: v for k, v in slot.items() if k not in ('green_vertex_count', 'retained_color_vertices')}
                      for slot in quiet[name]] for name in ('baseline_slots', 'verification_slots')]
            assert plans[0] == plans[1] and not quiet['target_plan_changes']
            assert quiet['verification_slots'] == row['visible_target_slots']
            for retained in (*quiet['pre_quiet_slots'], *quiet['baseline_slots'], *quiet['verification_slots']):
                if retained['batch'].endswith('-wood'):
                    assert retained['green_vertex_count'] in (None, 0)
                    assert retained['green_vertex_count'] is not None or retained['retained_color_vertices'] == 0
            assert quiet['stats_before']['detail'] == row['tier'] and quiet['stats_before']['mode'] == row['season']
            assert quiet['programs']['observed_pending'] == quiet['programs']['failed'] == 0
            assert quiet['programs']['deferred_in_last_draw'] == quiet['programs']['shadow_held_in_last_draw'] == 0
            assert quiet['programs']['counters'].get('failed', 0) == 0
            assert all(not r['stems'] or r['fading'] == 0 for r in quiet['lod'].values())
            c = row['camera']
            pose = c['actual_eye_world'] + c['actual_target_world'] + [c['fov']]
            assert c['aspect'] == 1.6 and all(math.isfinite(v) for v in pose)
            if identity.startswith('cunningham-'):
                assert row['kind'] == 'cunningham' and len(row['actual_targets']) == 1
                target = row['actual_targets'][0]['target']
                assert target['id'] == f"front-yard.prairie_1824.shrub.{target['index']}"
                assert identity == f"cunningham-{target['index']}-{row['tier']}-{row['season']}"
                assert (target['e'], target['n']) == ((1384.93, -3285.84) if target['index'] == 0 else (1385.93, -3294.34))
                assert target['index'] in (0, 1) and target['h'] == 1.08 and target['width'] == 1.19
                assert c['fov'] == 74 and c['basis']['range_m'] == 2.5 and c['basis']['yaw_deg'] == 248
                assert c['eye_EN_height'][2] == 1.7
                key = target['id']
            else:
                assert identity in ('quartet-full-summer', 'quartet-light-summer', 'standard-full-summer')
                assert row['season'] == 'summer' and c['basis'] == camera['cameras'][row['kind']]
                key = row['kind']
                if row['kind'] == 'quartet':
                    ids = {f'front-yard.prairie_1729.shrub.{i}' for i in (4, 5, 6, 7)}
                    assert {t['target']['id'] for t in row['actual_targets']} == ids
                    assert entry['visibly_readable_target_ids'] and set(entry['visibly_readable_target_ids']) <= ids
                    assert set(entry['occlusion_reviewed_target_ids']) == ids and entry['occlusion_observations']
                    assert entry['all4_unoccluded_claimed'] is False
                else:
                    assert row['kind'] == 'standard' and row['tier'] == 'full'
                    assert [t['target']['id'] for t in row['actual_targets']] == ['front-yard.prairie_1729.shrub.1']
            if key in poses:
                assert len(poses[key]) == len(pose) and all(abs(x-y) < 1e-8 for x, y in zip(poses[key], pose))
            poses[key] = pose
            for target in row['actual_targets']:
                t, stem = target['target'], target['stem']
                recipe = {'globe': 'thuja_globe', 'column': 'thuja_column', 'standard': 'standard_ball'}[t['plant']]
                assert stem['evergreen'] is True and stem['species'] == t['expected_species'] == recipe
                assert stem['arch'] == t['expected_arch'] == recipe
                root = [stem[k] for k in ('x', 'y', 'z', 'h', 'crownW')]
                if t['id'] in roots:
                    assert all(abs(x-y) < 1e-8 for x, y in zip(roots[t['id']], root))
                roots[t['id']] = root
            for slot in row['visible_target_slots']:
                assert slot['object_ancestors_visible'] and slot['camera_layers_compatible'] and slot['material_visible']
                assert slot['geometry_range']['vertexCount'] > 0 and slot['geometry_range']['indexCount'] > 0
                if slot['batch'].endswith('-wood'):
                    assert slot['material_name'] == 'timber-wood'
                    assert slot['green_vertex_count'] in (None, 0)
                    assert slot['green_vertex_count'] is not None or slot['retained_color_vertices'] == 0
                else:
                    assert slot['batch'].endswith('-leaves') and slot['material_name'] == 'timber-leaves'
                    assert slot['alpha_test'] == .38 and slot['map_uuid']
                    assert slot['leaf_flutter'] == (0 if row['tier'] == 'light' else 1)
                    if slot['cast_shadow']:
                        assert slot['map_uuid'] == slot['depth_map_uuid'] == slot['distance_map_uuid']
                        assert slot['alpha_test'] == slot['depth_alpha_test'] == slot['distance_alpha_test']
    assert seen == EXPECTED and len(groups['images']) == 27

    generic = read(q['generic_state_qualification'])
    assert generic['schema'] == 'living-flora-final-clipped-state-qualification/v1'
    assert generic['complete'] is True and generic['exit_code'] == 0
    identities(generic, tree_key='tree')
    assert generic['base'] == source['base'] and generic['old_receipt_pass_inherited'] is False
    assert generic['browser_launched'] is False and generic['native_gate_claimed'] is False
    assert generic['files']['source_pin']['sha256'] == pin_ref['sha256']
    assert read(generic['files']['source_pin']) == pin_document
    assert generic['wrapper']['sha256'] == generic['executed_wrapper']['sha256'] == protocol['generic_core_fire_proof']['final_wrapper']['sha256']
    assert generic['original_harness']['sha256'] == '25b9ceb528790390fbee86380dcabbc4bb9b71dbc084bd297f820408c3573b5a'
    assert generic['historical_receipt_not_inherited']['sha256'] == 'f736ba600185c51fdb3e97897a3aba839bb670ed0d8d13dddc7d60d58030c0a1'
    for row in (generic['wrapper'], generic['executed_wrapper'], generic['source_guard_helper'],
                generic['original_harness'], generic['historical_receipt_not_inherited'], *generic['files'].values()):
        bind(row)
    for key in ('source_guard_before', 'source_guard_after'):
        guarded = read(generic['files'][key])
        identities(guarded, tree_key='tree')
        assert guarded['base'] == source['base']
    cov = generic['coverage']
    assert cov['template_contexts'] == 96 and cov['seeds'] == [1, 3866, 98765]
    assert set(cov['habits']) == {'arborvitae', 'column', 'globe', 'standard'}
    for flag in ('all_lod_coarse_close_paths', 'all4_evergreen_seasons', 'explicit_deciduous_winter',
                 'dead_snag_and_log', 'stable_partial_cover', 'no_foliage_coloured_opaque_wood',
                 'overlapping_snapshot_disposal', 'fire_lod_cull_reset_all3_tiers', 'full_upload_release'):
        assert cov[flag] is True
    raw = read(generic['files']['raw_review'])
    assert raw['schema'] == 'living-flora-clipped-independent-cpu-review/v1' and raw['complete'] is True
    assert raw['template_cases'] == len(raw['template_rows']) == 96
    contexts = {(r['key'], r['seed'], r['lod'], bool(r.get('coarse')), bool(r.get('fullSprays'))) for r in raw['template_rows']}
    paths = [('near', False, False), ('near', False, True), ('mid', False, False), ('mid', True, False),
             ('far', False, False), ('far', True, False), ('distant', False, False), ('distant', True, False)]
    assert contexts == {(key, seed, *path) for key in cov['habits'] for seed in cov['seeds'] for path in paths}
    for row in raw['template_rows']:
        assert row['evergreen_seasons'] == 4 and row['dead_states'] == 2 and row['deciduous_winter_leaf_area'] == 0
    assert len(raw['actual_primary_builder']) == 3 and {r['level'] for r in raw['actual_primary_builder']} == set(TIERS)
    for row in raw['actual_primary_builder']:
        assert row['seasons'] == row['stems'] == 4 and row['summer_winter_independent'] is True
        assert row['fire_states'] == ['burned', 'LOD/cull', 'reset']
        assert row['upload_release_checked'] is (row['level'] == 'full')
    expected_inputs = {'chicago/4d/renderers/web/js/'+name for name in
                       ('tree-model.js', 'tree-instances.js', 'front-yards.js', 'tree-phenology.js', 'season.js')}
    assert len(generic['primary_inputs']) == 5 and {r['path'] for r in generic['primary_inputs']} == expected_inputs
    for row in generic['primary_inputs']:
        assert row['actual_head_blob_verified'] is True
        bind({'path': str(R/row['path']), 'sha256': row['sha256']}, 'source_bindings')
    for row in raw['source_bindings']:
        bind(row)
    for name, sha in source['source_sha256'].items():
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
        bind({'path': str(R/name), 'sha256': sha}, 'source_bindings')
    for registry in groups.values():
        for row in registry.values():
            assert _digest(Path(row['path'])) == row['sha256'], row['path']
    assert read(pin_ref) == pin_document
    return {'complete': True, 'head': source['head'], 'tree': source['tree'], 'source_tree': source['tree'],
            'pr': source['pr'], 'receipt': receipt_ref, 'document': q, 'verifier': verifier_ref,
            **{key: list(rows.values()) for key, rows in groups.items()}}
