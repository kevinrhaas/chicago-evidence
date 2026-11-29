"""Qualify actual final flora reviews and actual-view ledgers; preparation is inert.

No browser, publisher, source/index/ref/E mutation, or hardware-performance claim.
Requires actual final Native/source proof and the independently frozen snapshot.
Each of the eight logical year/viewport cases may contain multiple original590s
bounded parts. Overlapping supplemental views are retained, never counted twice
toward required state coverage. No prepared/template file is a passing result.
"""
import argparse
import datetime
import hashlib
import itertools
import json
import math
import re
import struct
from pathlib import Path

from living_flora_source import A, R, SOURCE, W, load
from snapshot_living_flora_published import inventory
from solve_living_flora_k13_final_cameras import verify_camera_proof, dependencies as camera_dependencies

YEARS = ('1812', '1835', '1871', '1904')
VIEWPORTS = ('desktop', 'mobile')
SEASONS = ('summer', 'spring', 'fall', 'winter')
TIERS = ('full', 'balanced', 'light')
PRIMARY = {'1812': ('fort-garden', 'wild-vine'), '1835': ('doctor-garden', 'wild-vine'),
           '1871': ('water-tower', 'court-trees'), '1904': ('backyard-crops', 'front-evergreen')}
CAPTURES = ('full:summer', 'full:spring', 'full:fall', 'full:winter', 'balanced:summer', 'light:summer')
FIRE = {'before': (None, 'none'), 'catching': ('1871-10-09T01:32', 'burning'),
        'burnt': ('1871-10-10T08:30', 'burnt'), 'rewound': ('1871-10-08T20:50', 'before'), 'reset': (None, 'none')}
K13_ID = 'pullman_glasshouse_1800_calumet_pavilion'
K13_STANDS = ('conservatory-inside', 'conservatory-outside')
HEX64 = re.compile(r'[0-9a-f]{64}')


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def artifact(value):
    """W metadata or this task's explicit final visual output tree under /tmp."""
    path = Path(value)
    assert path.is_absolute(), str(path)
    path = path.resolve(strict=True)
    allowed = path.is_relative_to(W)
    if path.is_relative_to('/tmp'):
        parts = path.relative_to('/tmp').parts
        allowed = bool(parts and re.fullmatch(r'living-flora-final-visual-[A-Za-z0-9_-]+', parts[0]))
    assert allowed and path.is_file(), str(path)
    return path


def bound(row):
    path = artifact(row['path'])
    assert HEX64.fullmatch(row['sha256']) and digest(path) == row['sha256'], str(path)
    return path


def utc(value):
    result = datetime.datetime.fromisoformat(value.replace('Z', '+00:00'))
    assert result.tzinfo is not None
    return result


def expected_date(season, target):
    month = int(target[5:7])
    own = 'spring' if 3 <= month <= 5 else 'summer' if 6 <= month <= 8 else 'fall' if 9 <= month <= 11 else 'winter'
    return target if season == own else target[:4]+'-'+{'spring': '04-15', 'summer': '07-15', 'fall': '10-15', 'winter': '02-15'}[season]


def quiet(state):
    q = state['quiet']; programs = q['programs']
    assert programs['observed_rekey_pending'] == 0
    assert programs['counters']['failed'] == 0
    assert programs['deferred_in_last_draw'] == programs['shadow_held_in_last_draw'] == 0
    assert 1 <= programs['draws_until_quiet'] <= 40
    assert programs['stability_verification_draws'] == 1
    for layer in ('timber', 'street', 'front'):
        row = q['lod'][layer]
        assert isinstance(row['stems'], int) and row['stems'] >= 0
        assert row['stems'] == 0 or row['fading'] == 0, (layer, row)
    assert q['garden_distance_plan_settled'] is True and q['backyard_distance_plan_settled'] is True
    for name in ('garden', 'backyard'):
        proof = q['distance_plan_proof'][name]
        assert proof['stable'] is True and proof['before'] == proof['after']
        assert proof['method'].startswith('Required actual settle(camera), then repeated settle(camera), update(0,camera), real raster/shadow draw')
        plan = proof['after']; assert HEX64.fullmatch(plan['plan_sha256'])
        assert plan['stats'] == state[name] and isinstance(plan['object_count'], int) and plan['object_count'] > 0
        for batch in plan['crop_batches']:
            assert batch['name'].startswith('garden-crops:' if name == 'garden' else 'back-yards-crops:')
            assert 0 <= batch['visible_slots'] <= batch['active_slots']
            assert sum(count for _, count in batch['geometry_visibility_counts']) == batch['active_slots']


def glb_document(path):
    payload = path.read_bytes()
    assert payload[:4] == b'glTF' and struct.unpack_from('<II', payload, 4) == (2, len(payload))
    length, kind = struct.unpack_from('<II', payload, 12)
    assert kind == 0x4E4F534A
    return json.loads(payload[20:20+length])


def k13_source(report, site, auth):
    source = report['k13_source']
    assert source['structure_id'] == K13_ID and source['phase'] == 'as_standing_1904'
    assert source['archetype'] == 'k13_conservatories' and source['original_material_role'] == 'k13_foliage'
    sidecar = source['sidecar']; rel = f'data/sidecars/1904/{K13_ID}.json'
    assert sidecar['published'] == rel and sidecar['source'] == 'chicago/4d/'+rel
    assert digest(R/sidecar['source']) == sidecar['source_sha256'] and digest(site/rel) == sidecar['published_sha256']
    document = json.loads((site/rel).read_text())
    assert document == json.loads((R/sidecar['source']).read_text())
    assert document['id'] == K13_ID and document['phase'] == source['phase'] and document['archetype'] == source['archetype']
    asset = source['asset']
    assert document['asset'] == f'gltf/{K13_ID}__as_standing_1904.glb'
    assert asset['published'] == 'data/'+document['asset'] and asset['source'] == 'chicago/4d/assets/web/'+Path(document['asset']).name
    assert digest(R/asset['source']) == digest(site/asset['published']) == asset['sha256']
    gltf = glb_document(site/asset['published'])
    materials = [(i, material) for i, material in enumerate(gltf['materials']) if material.get('name') == 'k13_foliage']
    assert len(materials) == 1
    index, material = materials[0]
    assert source['material_index'] == index and source['material_alpha_mode'] == material.get('alphaMode', 'OPAQUE') == 'OPAQUE'
    assert source['material_has_base_color_texture'] is False and not material.get('pbrMetallicRoughness', {}).get('baseColorTexture')
    primitives = []
    for mesh_index, mesh in enumerate(gltf['meshes']):
        for primitive_index, primitive in enumerate(mesh['primitives']):
            if primitive.get('material') == index:
                primitives.append({'mesh_index': mesh_index, 'primitive_index': primitive_index, 'material_index': index,
                                   'position_accessor': primitive['attributes']['POSITION'], 'index_accessor': primitive['indices'],
                                   'vertex_count': gltf['accessors'][primitive['attributes']['POSITION']]['count'],
                                   'index_count': gltf['accessors'][primitive['indices']]['count']})
    assert primitives and source['foliage_primitives'] == primitives
    proof = source['camera_source_proof']; proof_path = bound(proof)
    camera_proof = verify_camera_proof(proof_path, auth)
    assert camera_proof['structure_id'] == K13_ID
    assert camera_proof['sidecar']['sha256'] == sidecar['source_sha256'] and camera_proof['web']['sha256'] == asset['sha256']
    assert proof['master_source'] == 'chicago/4d/assets/gltf/'+Path(document['asset']).name
    assert Path(camera_proof['master']['path']).resolve() == (R/proof['master_source']).resolve()
    assert digest(R/proof['master_source']) == proof['master_sha256'] == camera_proof['master']['sha256']
    return camera_proof


def shelf_probe(state, camera_proof):
    """Exact K13 foliage exemption only; no general indoor-floor claim."""
    probe = state['shelter_probe']
    assert probe['structure_id'] == K13_ID and probe['archetype'] == 'k13_conservatories'
    assert probe['original_material_role'] == 'k13_foliage'
    assert probe['source_role_verified'] is True
    assert probe['camera_frame'] == state['pose']['frame'] == 'structure-local'
    assert state['pose']['structure_id'] == K13_ID
    cameras = {c['id']: c for c in camera_proof['cameras']}
    camera = cameras['conservatory-indoor' if state['pose']['id'] == 'conservatory-inside' else 'conservatory-outdoor']
    assert probe['local_eye_xyz'] == state['pose']['eye'] == camera['master_local_eye_xyz']
    assert probe['local_target_xyz'] == state['pose']['target'] == camera['master_local_target_xyz']
    matrix = probe['placement_matrix']; assert len(matrix) == 16 and all(math.isfinite(v) for v in matrix)
    def transformed(point):
        return [sum(matrix[col*4+row]*point[col] for col in range(3))+matrix[12+row] for row in range(3)]
    for local, actual in [(probe['local_eye_xyz'], probe['world_eye_xyz']), (probe['local_target_xyz'], probe['world_target_xyz'])]:
        assert len(actual) == 3 and all(abs(v-w) < 1e-7 for v, w in zip(transformed(local), actual))
    assert state['eye'] == probe['world_eye_xyz']
    assert probe['season_snow_uniform'] == (1 if state['season'] == 'winter' else 0)
    sheltered = probe['sheltered_batches']; outside = probe['unflagged_target_batches']
    assert sheltered and outside, 'Actual post-batch flagged and unflagged target pieces are required'
    for batch in sheltered:
        assert K13_ID in batch['structure_ids'] and batch['material_name'] == 'merged'
        assert batch['season_exposure'] == 'sheltered-foliage'
        assert batch['compiled'] is True and batch['has_snow_uniform'] is False and batch['has_season_kind_uniform'] is False
    assert all(batch['season_exposure'] != 'sheltered-foliage' for batch in outside)
    if state['season'] == 'winter':
        assert any(K13_ID in batch['structure_ids'] and batch['compiled'] and batch['has_snow_uniform'] and batch['has_season_kind_uniform'] for batch in outside), 'Unflagged target material keeps the existing seasonal patch'
    return probe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index', required=True, help='Actual hash-bound case/ledger index, never the interface/template')
    parser.add_argument('--k13-camera-proof', required=True, help='Actual final-source v3 revalidation receipt')
    parser.add_argument('--out', default=str(W/'living-flora-final-visual-qualification.json'))
    args = parser.parse_args()
    out = Path(args.out)
    assert out.is_absolute() and out.parent.resolve().is_relative_to(W)
    assert not out.exists() and not out.is_symlink(), 'A qualification receipt is immutable; use a new path'
    assert not out.is_relative_to(R) and not out.is_relative_to(W/'chicago-evidence')
    auth = load()
    source_sha = digest(SOURCE)
    camera_path = artifact(args.k13_camera_proof); camera_sha = digest(camera_path)
    camera_input = {'path': str(camera_path), 'sha256': camera_sha}
    camera_revalidation = verify_camera_proof(camera_path, auth)
    index_path = artifact(args.index); index_sha = digest(index_path)
    index = json.loads(index_path.read_text())
    assert index['schema'] == 'living-flora-visual-case-index/v1'
    assert index['head'] == auth['head'] and index['source_tree'] == auth['tree']
    expectation = index['expected']
    for name, values in [('years', YEARS), ('viewports', VIEWPORTS), ('seasons', SEASONS), ('tiers', TIERS)]:
        assert set(expectation[name]) == set(values), name
    assert {year: tuple(expectation['primary_stands'][year]) for year in YEARS} == PRIMARY
    assert set(expectation['capture_pairs']) >= set(CAPTURES)
    assert set(expectation['fire_conditions']) == set(FIRE)
    assert expectation['wind_clock_seconds'] == [0, 5.5]
    extra = expectation['additional_state_sets']
    assert len(extra) == 1
    extra = extra[0]
    assert extra['id'] == 'k13-sheltered-foliage' and extra['year'] == '1904'
    assert set(extra['viewports']) == set(VIEWPORTS) and set(extra['tiers']) == {'full', 'light'}
    assert set(extra['seasons']) == {'summer', 'winter'} and tuple(extra['stands']) == K13_STANDS
    assert extra['structure_id'] == K13_ID and extra['archetype'] == 'k13_conservatories'
    assert extra['original_material_role'] == 'k13_foliage'
    snapshot_path = bound(index['snapshot_receipt']); snapshot_sha = digest(snapshot_path)
    snapshot = json.loads(snapshot_path.read_text())
    assert snapshot['complete'] is True and snapshot['head'] == auth['head'] and snapshot['source_tree'] == auth['tree']
    for flag in ('all_paths_modes_bytes_hashes_match', 'source_enumeration_unchanged_before_after',
                 'hardlinks_only_from_immutable_prior', 'no_mutable_source_or_app_inodes_shared',
                 'copy_is_independent_of_future_publishes', 'no_source_substitution'):
        assert snapshot[flag] is True, flag
    site = Path(snapshot['path']).resolve(strict=True)
    assert site.parent == Path('/tmp') and re.fullmatch(r'living-flora-final-published(?:-[A-Za-z0-9_-]+)?', site.name)
    entries, _ = inventory(site)
    assert entries == snapshot['entries'] and entries['.']['sha256'] == snapshot['publication_merkle_sha256']
    for rel, sha in snapshot['published_sha256'].items():
        assert digest(site/rel) == sha, rel
    assert snapshot['source_proof_sha256'] == source_sha
    snapshot_identity = {'path': str(snapshot_path), 'sha256': snapshot_sha, 'published_path': str(site),
                         'publication_merkle_sha256': snapshot['publication_merkle_sha256']}
    for p in ('build.json', 'data/prebuilt/index.json'):
        assert entries[p]['type'] == 'file'
    records = {year: json.loads((site/f'data/scenes/{year}.json').read_text()) for year in YEARS}
    garden_docs = {year: json.loads((site/f'data/gardens/{year}.json').read_text()) for year in ('1812', '1835')}
    front_doc = json.loads((site/'data/front_yards/1904.json').read_text())
    context_doc = json.loads((site/'data/context/1871.json').read_text())
    street_doc = json.loads((site/'data/street_trees/1871.json').read_text())
    review_helpers = {row['sha256']: bound(row) for row in index['review_helpers']}
    drivers = {row['sha256']: bound(row) for row in index['drivers']}
    camera_sources = {row['sha256']: bound(row) for row in index['camera_source_proofs']}
    camera_dependency_files = {row['sha256']: bound(row) for row in index['camera_proof_dependencies']}
    assert review_helpers and drivers and camera_sources == {camera_sha: camera_path}
    assert camera_dependency_files == {row['sha256']: artifact(row['path']) for row in camera_dependencies(camera_revalidation)}
    expected_ids = {f'{year}-{viewport}' for year, viewport in itertools.product(YEARS, VIEWPORTS)}
    assert len(index['cases']) == 8 and {case['id'] for case in index['cases']} == expected_ids
    images = {}; cases = []; state_keys = set(); required_states = set(); capture_keys = set()
    for year, viewport in itertools.product(YEARS, VIEWPORTS):
        for tier, season, stand in itertools.product(TIERS, SEASONS, PRIMARY[year]):
            required_states.add((year, viewport, tier, season, stand))
    for viewport, tier, season, stand in itertools.product(VIEWPORTS, ('full', 'light'), ('summer', 'winter'), K13_STANDS):
        required_states.add(('1904', viewport, tier, season, stand))
    observed_rows = 0
    for case in index['cases']:
        case_id = case['id']; year, viewport = case_id.split('-')
        assert case['year'] == year and case['viewport'] == viewport
        parts = case['parts']; assert parts
        part_proofs = []; case_states = []; fire_ids = set(); wind_clocks = set(); shelter_rows = []
        for part in parts:
            report_path = bound(part['report']); invocation_path = bound(part['invocation'])
            report = json.loads(report_path.read_text()); invocation = json.loads(invocation_path.read_text())
            assert report['schema'] == 'living-flora-visual-case/v1' and report['complete'] is True
            assert report['year'] == year and report['viewport'] == viewport and report['release_qualification'] is False
            assert report['source']['head'] == auth['head'] and report['source']['tree'] == auth['tree']
            assert Path(report['source']['repo']).resolve() == R.resolve() and Path(report['source']['site']).resolve() == site
            assert report['snapshot_receipt'] == snapshot_identity
            assert report['camera_proof_input'] == invocation['camera_proof_input'] == camera_input
            assert invocation['camera_proof_unchanged'] is True
            assert invocation['complete'] is True and invocation['passed'] is True
            assert invocation['exit_code'] == 0 and invocation['timed_out'] is False and invocation['child_cap_seconds'] == 590
            assert invocation['head'] == auth['head'] and invocation['tree'] == auth['tree'] and Path(invocation['site']).resolve() == site
            assert invocation['helper_unchanged'] is True and invocation['helper_sha256'] == report['helper']['sha256']
            helper_sha = invocation['helper_sha256']; assert helper_sha in review_helpers
            driver_sha = invocation['driver_sha256']; assert driver_sha in drivers
            assert invocation['report_sha256'] == digest(report_path)
            log = artifact(Path(invocation['out'])/'run.log')
            assert digest(log) == invocation['log_sha256'] and re.search(r'^PASS '+re.escape(year+' '+viewport)+r':', log.read_text(errors='replace'), re.M)
            assert utc(report['started_utc']) <= utc(report['completed_utc'])
            for key in ('page_errors', 'shader_errors', 'picture_errors'):
                assert report[key] == [], (case_id, key)
            assert not any(r['required'] for r in report['failed_responses'])
            assert not any(r['required'] for r in report['failed_requests'])
            assert all(r['error'] == 'net::ERR_ABORTED' for r in report['canceled_requests'])
            assert report['picture_teardown']['settled'] is True
            assert report['checks'] and all(row['ok'] is True for row in report['checks'])
            for row in report['source']['binding']:
                assert digest(R/row['source']) == row['source_sha256'] and digest(site/row['published']) == row['published_sha256']
                assert snapshot['entries'][row['published']]['sha256'] == row['published_sha256']
            for row in report['source']['generatedBinding']:
                assert snapshot['entries'][row['published']]['sha256'] == row['sha256']
            camera_proof = k13_source(report, site, auth) if year == '1904' else None
            if year == '1904':
                ref = report['k13_source']['camera_source_proof']
                assert ref['sha256'] in camera_sources and Path(ref['path']).resolve() == camera_sources[ref['sha256']]
            if year != '1904':
                assert report['k13_source'] is None
            requested = report['requested']; tiers = requested['tiers']; seasons = requested['seasons']
            stands = [s['id'] for s in report['stands']]
            assert len(stands) == len(set(stands)) and set(stands) <= set(PRIMARY[year]+(K13_STANDS if year == '1904' else ()))
            assert set(requested['stands'].split(',')) == set(stands)
            assert set(tiers) <= set(TIERS) and set(seasons) <= set(SEASONS)
            actual_rows = [(row['tier'], row['season'], row['stand']) for row in report['rows']]
            assert len(actual_rows) == len(set(actual_rows)) and set(actual_rows) == set(itertools.product(tiers, seasons, stands))
            declared_images = {row['file']: row for row in report['screenshots']}
            assert len(declared_images) == len(report['screenshots'])
            referenced = set()

            def image_row(filename, state, stand, condition, metadata):
                assert Path(filename).name == filename and filename in declared_images
                path = artifact(report_path.parent/filename)
                declared = declared_images[filename]
                assert digest(path) == declared['sha256'] and path not in images
                assert declared['tier'] == state['detail'] and declared['season'] == state['season'] and declared['stand'] == stand
                referenced.add(filename)
                result = {'path': str(path), 'sha256': declared['sha256'], 'case_id': case_id, 'year': year,
                          'viewport': viewport, 'tier': state['detail'], 'season': state['season'], 'stand': stand,
                          'condition': condition, 'observed_date': state['sunDate'], **metadata}
                images[path] = result
                return result

            for row in report['rows']:
                tier, season, stand = row['tier'], row['season'], row['stand']
                assert row['detail'] == tier and row['sunDate'] == expected_date(season, records[year]['target_date'])
                assert row['pose']['id'] == stand
                quiet(row); key = (year, viewport, tier, season, stand); state_keys.add(key); observed_rows += 1
                case_states.append({'tier': tier, 'season': season, 'stand': stand, 'observed_date': row['sunDate']})
                if year in garden_docs:
                    assert row['garden']['gardens'] == len(garden_docs[year]['gardens']) and row['garden']['season'] == season
                    if stand == 'wild-vine':
                        vine = row['vine_probe']; assert vine['observed_in_current_build'] is True and vine['camera_on_dry_ground'] is True
                        assert vine['plant']['form'] == 'vine_drape' and vine['plant']['species'] in ('vitis_riparia', 'parthenocissus_quinquefolia')
                        assert row['pose']['plant'] == vine['plant']
                elif year == '1904':
                    assert row['backyard']['season'] == season and row['front']['mode'] == season
                    if stand == 'front-evergreen':
                        probe = row['evergreen_probe']; ref = probe['source_record']; stem = probe['observed_stem']
                        assert ref['dataset'] == 'data/front_yards/1904.json' and ref['parcel'] == 'prairie_1808' and ref['plant'] == 'arborvitae'
                        lot = next(l for l in front_doc['lots'] if l['parcel'] == ref['parcel'])
                        assert any(abs(p[0]-ref['e']) < 1e-8 and abs(p[1]-ref['n']) < 1e-8 and p[2] == ref['plant'] for p in lot['shrubs'])
                        assert stem['evergreen'] is True and stem['species'] == 'thuja_occidentalis'
                        assert math.hypot(stem['x']-ref['e'], stem['z']+ref['n']) < .01 and probe['visible_leaf_slots']
                    if stand in K13_STANDS:
                        shelf_probe(row, camera_proof); shelter_rows.append({'tier': tier, 'season': season, 'stand': stand})
                else:
                    assert row['street']['context'] == len(context_doc['trees'])
                    assert row['streetRecords'] == len(street_doc['trees'])+len(street_doc.get('ground_trees', []))
                    assert row['street']['burnt'] == 0
                if 'image' in row:
                    image_row(row['image'], row, stand, 'before-fire' if year == '1871' else 'season', {})
                    capture_keys.add(key)
            for row in report['motion']:
                clock = row['gust_clock_seconds']; assert clock in (0, 5.5)
                state = row['state']; quiet(state)
                assert state['season'] == 'summer' and state['sunDate'] == expected_date('summer', records[year]['target_date'])
                stand = state['pose']['id']
                image_row(row['image'], state, stand, 'wind', {'gust_clock_seconds': clock})
                if stand == PRIMARY[year][0]:
                    wind_clocks.add(clock)
            if year != '1871':
                assert report['fire'] == []
            for row in report['fire']:
                assert year == '1871' and row['id'] in FIRE
                iso, phase = FIRE[row['id']]
                assert row['at'] == iso and row['court']['phase'] == phase and row['light'] is False
                if row['id'] == 'burnt':
                    assert row['burnt'] > 0
                elif row['id'] == 'catching':
                    assert row['burnt'] >= 0
                else:
                    assert row['burnt'] == 0
                state = row['scene']; quiet(state)
                assert state['season'] == 'summer' and state['sunDate'] == expected_date('summer', records[year]['target_date'])
                assert state['pose']['id'] == 'court-trees'
                image_row(row['image'], state, 'court-trees', row['id'], {'fire_time': iso})
                fire_ids.add(row['id'])
            assert referenced == set(declared_images), 'Every declared screenshot must belong to an actual observed state'
            proof = {'report_path': str(report_path), 'report_sha256': digest(report_path),
                     'invocation_path': str(invocation_path), 'invocation_sha256': digest(invocation_path),
                     'log_path': str(log), 'log_sha256': digest(log), 'helper_path': str(review_helpers[helper_sha]),
                     'helper_sha256': helper_sha, 'runtime_helper_path': report['helper']['path'],
                     'driver_path': str(drivers[driver_sha]), 'driver_sha256': driver_sha,
                     'camera_proof_input': camera_input,
                     'state_rows': len(report['rows']), 'screenshot_count': len(declared_images),
                     'separately_retained_transport_cancellations': len(report['canceled_requests'])}
            part_proofs.append(proof)
        assert wind_clocks == {0, 5.5}, (case_id, 'actual primary-plant wind pair absent')
        assert fire_ids == (set(FIRE) if year == '1871' else set())
        case_proof = {'id': case_id, 'year': year, 'viewport': viewport, 'parts': part_proofs,
                      'states': case_states, 'fire_conditions': sorted(fire_ids), 'wind_clock_seconds': sorted(wind_clocks),
                      'sheltered_conservatory_states': shelter_rows,
                      'screenshot_count': sum(p['screenshot_count'] for p in part_proofs)}
        if len(part_proofs) == 1:
            case_proof.update(part_proofs[0])
        cases.append(case_proof)
    assert required_states <= state_keys, sorted(required_states-state_keys)
    for year, viewport in itertools.product(YEARS, VIEWPORTS):
        for pair, stand in itertools.product(expectation['capture_pairs'], PRIMARY[year]):
            tier, season = pair.split(':')
            assert (year, viewport, tier, season, stand) in capture_keys
    for viewport, tier, season, stand in itertools.product(VIEWPORTS, ('full', 'light'), ('summer', 'winter'), K13_STANDS):
        assert ('1904', viewport, tier, season, stand) in capture_keys
    ledger_proofs = []; viewed = {}
    assert index['view_ledgers'], 'Actual-view ledgers are required'
    for ledger_ref in index['view_ledgers']:
        ledger_path = bound(ledger_ref); ledger = json.loads(ledger_path.read_text())
        assert ledger['schema'] == 'living-flora-visual-view-ledger/v1'
        assert ledger['head'] == auth['head'] and ledger['source_tree'] == auth['tree'] and ledger['snapshot_receipt_sha256'] == snapshot_sha
        assert ledger['method'] == 'functions.view_image' and ledger['reviewer'] and ledger['images']
        for row in ledger['images']:
            image_path = artifact(row['path']); assert image_path in images and image_path not in viewed
            assert row['sha256'] == images[image_path]['sha256'] == digest(image_path)
            assert row['viewed'] is True and row['acceptable_for_this_batch'] is True
            assert isinstance(row['observations'], list) and row['observations'] and all(isinstance(s, str) and s.strip() for s in row['observations'])
            utc(row['viewed_at_utc']); viewed[image_path] = {'ledger_path': str(ledger_path), 'viewed_at_utc': row['viewed_at_utc']}
        ledger_proofs.append({'path': str(ledger_path), 'sha256': digest(ledger_path), 'image_count': len(ledger['images'])})
    assert set(viewed) == set(images), {'not_actually_viewed': sorted(map(str, set(images)-set(viewed)))}
    assert digest(index_path) == index_sha and digest(snapshot_path) == snapshot_sha and digest(SOURCE) == source_sha
    for registry in (review_helpers, drivers, camera_sources, camera_dependency_files):
        assert all(digest(path) == sha for sha, path in registry.items())
    assert load() == auth
    output = {'schema': 'living-flora-final-visual-qualification/v1', 'complete': True,
              'head': auth['head'], 'source_tree': auth['tree'], 'pr': auth['pr'],
              'source_proof': {'path': str(SOURCE), 'sha256': source_sha},
              'snapshot_receipt': snapshot_identity, 'input_index': {'path': str(index_path), 'sha256': index_sha},
              'coverage': {'expected_case_ids': sorted(expected_ids), 'completed_case_ids': sorted(c['id'] for c in cases),
                           'years': list(YEARS), 'viewports': list(VIEWPORTS), 'seasons': list(SEASONS), 'tiers': list(TIERS),
                           'state_combinations': 96, 'observed_camera_rows': observed_rows, 'required_camera_rows': len(required_states),
                           'all_years_both_viewports_all4seasons_all3tiers': True, 'real_vine_views': True,
                           'evergreen_1904_views': True, 'fire_conditions': list(FIRE), 'program_and_lod_quiet_verified': True,
                           'zero_real_errors': True, 'sheltered_conservatory_views': True, 'k13_source_proofs_verified': True,
                           'camera_revalidation_chain_verified': True,
                           'expanded_case_inventory': index['expected']['additional_state_sets']},
              'cases': cases, 'images': [{**row, 'actual_view': viewed[path]} for path, row in sorted(images.items(), key=lambda x: str(x[0]))],
              'view_ledgers': ledger_proofs,
              'camera_source_proofs': [{'path': str(path), 'sha256': sha} for sha, path in sorted(camera_sources.items())],
              'camera_proof_dependencies': [{'path': str(path), 'sha256': sha} for sha, path in sorted(camera_dependency_files.items())],
              'camera_source_proof_kind': camera_revalidation.get('proof_kind', 'unchanged-assets-v2-ray-revalidation'),
              'all_images_actually_viewed': True, 'viewed_image_count': len(viewed),
              'limits': ['Supplemental real-app visual/state review; original Native, published smoke, stock/moving/upload policies qualify separately.',
                         'Headless software-renderer stills establish no hardware frame-rate claim or perfect photorealism.',
                         'Seasons are viewing reconstructions; fire comparisons deliberately retain the same daylight/summer view while actual mapped fire state changes.',
                         'The shelter assertion is only exact k13_conservatories with original k13_foliage; general indoor floors/other vegetation are not certified.'],
              'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    with out.open('x') as stream:
        json.dump(output, stream, indent=2); stream.write('\n')
    print(json.dumps({k: output[k] for k in ['complete', 'head', 'source_tree', 'viewed_image_count', 'coverage', 'time_utc']}), flush=True)


if __name__ == '__main__':
    main()
