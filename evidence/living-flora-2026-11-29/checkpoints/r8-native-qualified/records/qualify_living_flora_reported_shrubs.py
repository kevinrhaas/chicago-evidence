"""Qualify the separate27 final real-shrub images and fresh generic core proof.

Importing is inert. Diagnostic/manual/precommit images never qualify. This
supplements the unchanged138 image review and the original release commands.
"""
import argparse
import datetime
import hashlib
import json
import math
from pathlib import Path
from run_living_flora_reported_shrubs import digest, ref, read_ref, check_source, tree_blobs, R, W


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--index', required=True)
    p.add_argument('--generic-state-receipt', required=True)
    p.add_argument('--out', required=True)
    a = p.parse_args()
    from living_flora_source import load, SOURCE
    source = load(); source_ref = ref(SOURCE)
    final = Path(a.out).resolve()
    assert final.parent == W and final.name.startswith('living-flora-reported-shrub-qualification')
    assert not final.exists(), 'Never overwrite an outcome'
    index_ref = ref(a.index); index = read_ref(index_ref)
    assert index['schema'] == 'living-flora-reported-shrub-case-index/v1' and index['mode'] == 'FINAL'
    assert index['head'] == source['head'] and index['source_tree'] == source['tree']
    assert index['source_proof'] == source_ref
    expected_parts = {'cunningham-full', 'cunningham-balanced', 'cunningham-light', 'shape-controls'}
    assert len(index['parts']) == 4 and {r['part'] for r in index['parts']} == expected_parts
    expected = {f'cunningham-{i}-{tier}-{s}' for i in [0,1] for tier in ['full','balanced','light']
                for s in ['spring','summer','fall','winter']} | {
                    'quartet-full-summer', 'quartet-light-summer', 'standard-full-summer'}
    dates = {'spring':'1904-04-15', 'summer':'1904-07-01', 'fall':'1904-10-15', 'winter':'1904-02-15'}
    parts, images, seen, poses, roots, helper_registry = [], [], set(), {}, {}, {}
    snapshot_refs, camera_refs, interface_refs, camera_dependencies = [], [], [], []
    for part in index['parts']:
        invocation = read_ref(part['invocation']); report = read_ref(part['report'])
        assert invocation['schema'] == 'living-flora-reported-shrub-invocation/v1'
        assert invocation['complete'] is True and invocation['passed'] is True
        assert invocation['exit_code'] == 0 and invocation['timed_out'] is False and invocation['cap_seconds'] == 590
        assert invocation['helper_unchanged'] and invocation['driver_unchanged'] and invocation['guard_error'] is None
        for row in [invocation['helper'], invocation['driver'], invocation['log'], invocation['guard_before'], invocation['guard_after']]:
            assert ref(row['path']) == row
        assert invocation['report'] == part['report']
        assert report['schema'] == 'living-flora-reported-shrub-capture/v1' and report['complete'] is True
        assert report['mode'] == invocation['mode'] == 'FINAL'
        assert report['diagnostic_only'] is False and report['head_is_dirty_candidate'] is False
        assert report['release_qualification'] is False
        for obj in (invocation, report):
            assert obj['head'] == source['head'] and obj['source_tree'] == source['tree'] and obj['part'] == part['part']
        assert report['committed_head_tree'] == source['tree']
        assert report['binding'] == invocation['binding'] and report['helper'] == invocation['helper']
        binding = read_ref(report['binding']); check_source(binding)
        assert binding['source_proof'] == source_ref and binding['mode'] == 'FINAL'
        assert binding['committed_head_tree'] == binding['source_tree'] == source['tree']
        assert binding['publisher_receipt'] is None
        snapshot_refs.append(binding['snapshot_receipt']); camera_refs.append(binding['camera_plan']); interface_refs.append(binding['interface'])
        camera_dependencies.extend(binding['camera_dependencies'])
        camera_plan = read_ref(binding['camera_plan']); protocol = read_ref(binding['interface'])
        assert invocation['helper'] == protocol['capture_helper']
        assert invocation['driver'] == protocol['driver'] and ref(__file__) == protocol['qualifier']
        front_doc=json.loads((Path(binding['site'])/'data/front_yards/1904.json').read_text())
        assert report['boot_ready_early_hold'] is True
        assert report['guard_before']['source_and_publication_unchanged'] is True
        assert report['guard_after']['source_and_publication_unchanged'] is True
        assert report['guard_before']['camera_source_inputs_and_assets_verified'] is True
        assert report['guard_after']['camera_source_inputs_and_assets_verified'] is True
        for guard in [report['guard_before'], report['guard_after'], read_ref(invocation['guard_before']), read_ref(invocation['guard_after'])]:
            assert guard['published_geometry_original_sheet_check_passed'] is True
            checked=guard['stock_sheet_check']; assert checked['original_read_only_check'] is True and checked['exit_code']==0
            assert checked['command'][-1]=='--check' and ref(checked['helper']['path'])==checked['helper']
            assert hashlib.sha256(checked['stdout'].encode()).hexdigest()==checked['stdout_sha256']
            assert hashlib.sha256(checked['stderr'].encode()).hexdigest()==checked['stderr_sha256']
        assert report['original_picture_helpers']['verbatim'] is True
        assert report['original_picture_helpers']['cap_ms'] == 60000 and report['original_picture_helpers']['quiet_ms'] == 3000
        assert digest(report['original_picture_helpers']['path']) == report['original_picture_helpers']['sha256']
        assert report['picture_teardown']['settled'] is True
        assert not report['page_errors'] and not report['shader_errors'] and not report['picture_errors']
        assert not any(r['required'] for r in report['failed_responses'])
        assert not any(r['required'] for r in report['failed_requests'])
        assert all(r['error'] == 'net::ERR_ABORTED' for r in report['canceled_requests'])
        rows = {r['id']:r for r in report['rows']}
        assert len(rows) == len(report['rows']) == len(report['images'])
        assert set(rows) == set(report['expected_image_ids'])
        ledger_ref = part['view_ledger']; assert ref(ledger_ref['path']) == ledger_ref
        entries = [json.loads(s) for s in Path(ledger_ref['path']).read_text().splitlines() if s.strip()]
        viewed = {e['image_path']:e for e in entries}; assert len(viewed) == len(entries) == len(report['images'])
        for im in report['images']:
            assert im['id'] in expected and im['id'] not in seen; seen.add(im['id'])
            image_path = Path(im['path']).resolve()
            assert image_path.parent.name == part['part']
            assert image_path.parent.parent.parent == Path('/tmp')
            assert image_path.parent.parent.name.startswith('living-flora-reported-shrub-final-')
            assert image_path.name == im['id']+'.jpg' and digest(image_path) == im['sha256']
            entry = viewed[str(image_path)]
            assert entry['image_sha256'] == im['sha256']
            assert entry['actually_opened'] is True and entry['acceptable'] is True
            assert entry['reviewer'] and entry['observations'] and entry['viewed_utc']
            assert datetime.datetime.fromisoformat(entry['viewed_utc'].replace('Z','+00:00')).tzinfo is not None
            row = rows[im['id']]; assert row['date'] == dates[row['season']] == im['observed_date']
            if row['kind'] == 'quartet':
                ids={f'front-yard.prairie_1729.shrub.{i}' for i in [4,5,6,7]}
                assert entry['visibly_readable_target_ids'] and set(entry['visibly_readable_target_ids'])<=ids
                assert set(entry['occlusion_reviewed_target_ids'])==ids and entry['occlusion_observations']
                assert entry['all4_unoccluded_claimed'] is False
            q = row['quiet']; assert q['front_distance_plan_stable'] is True
            def placement_stats(raw):
                clean=json.loads(json.dumps(raw))
                if 'grown' in clean: clean['grown'].pop('saved',None)
                return clean
            def target_plan(slots):
                return [{k:v for k,v in slot.items() if k not in ['green_vertex_count','retained_color_vertices']} for slot in slots]
            assert q['placement_stats_before']==placement_stats(q['stats_before'])
            assert q['placement_stats_after']==placement_stats(q['stats_after'])
            assert q['placement_stats_before']==q['placement_stats_after']
            assert target_plan(q['baseline_slots'])==target_plan(q['verification_slots'])
            assert q['verification_slots']==row['visible_target_slots'] and not q['target_plan_changes']
            saved_before=q['stats_before'].get('grown',{}).get('saved')
            saved_after=q['stats_after'].get('grown',{}).get('saved')
            assert q['cumulative_saved_entries']['before']==saved_before and q['cumulative_saved_entries']['after']==saved_after
            assert q['cumulative_saved_entries']['delta']==(saved_after or 0)-(saved_before or 0)
            assert q['stats_before']['detail'] == row['tier'] and q['stats_before']['mode'] == row['season']
            assert q['programs']['observed_pending'] == 0 and q['programs']['counters'].get('failed',0) == 0
            assert q['programs']['deferred_in_last_draw'] == q['programs']['shadow_held_in_last_draw'] == q['programs']['failed'] == 0
            assert all(not v['stems'] or v['fading'] == 0 for v in q['lod'].values())
            camera = row['camera']; assert camera['aspect'] == 1.6
            assert all(math.isfinite(v) for v in camera['actual_eye_world']+camera['actual_target_world'])
            if row['kind'] == 'cunningham':
                assert camera['fov'] == 74 and camera['basis']['range_m'] == 2.5
                assert camera['basis']['yaw_deg'] == 248 and camera['eye_EN_height'][2] == 1.7
                assert abs(((camera['yaw_deg']-248+180)%360)-180) < 1e-9
                assert len(row['actual_targets']) == 1
                t = row['actual_targets'][0]['target']; stem = row['actual_targets'][0]['stem']
                assert t['parcel'] == 'prairie_1824' and t['index'] in (0,1) and t['plant'] == 'globe'
                assert (t['e'],t['n']) == ((1384.93,-3285.84) if t['index']==0 else (1385.93,-3294.34))
                assert t['h'] == 1.08 and t['width'] == 1.19
                assert im['id'] == f"cunningham-{t['index']}-{row['tier']}-{row['season']}"
                assert abs(camera['actual_target_world'][1]-stem['y']-.55)<1e-8
                clearance=next(p for p in protocol['reported_close_camera_source_clearance']['proofs'] if p['target_id']==t['id'])
                assert all(abs(camera['eye_EN_height'][i]-clearance['eye_EN'][i])<1e-8 for i in [0,1])
                key = t['id']; pose = camera['actual_eye_world']+camera['actual_target_world']+[camera['fov']]
                root = [stem['x'],stem['y'],stem['z'],stem['h'],stem['crownW']]
                if key in poses:
                    assert all(abs(x-y)<1e-8 for x,y in zip(poses[key],pose))
                    assert all(abs(x-y)<1e-8 for x,y in zip(roots[key],root))
                else:
                    poses[key],roots[key] = pose,root
            elif row['kind'] == 'quartet':
                assert im['id'] == f"quartet-{row['tier']}-summer" and row['season'] == 'summer'
                assert row['tier'] in ['full','light']
                assert {p['target']['index'] for p in row['actual_targets']} == {4,5,6,7}
                assert all(p['target']['parcel']=='prairie_1729' and p['target']['plant']=='column' for p in row['actual_targets'])
            else:
                assert row['kind'] == 'standard' and len(row['actual_targets']) == 1
                assert im['id'] == 'standard-full-summer' and row['tier'] == 'full' and row['season'] == 'summer'
                assert row['actual_targets'][0]['target']['id'] == 'front-yard.prairie_1729.shrub.1'
            if row['kind'] != 'cunningham':
                cp=camera_plan['cameras'][row['kind']]
                assert camera['basis'] == cp and camera['fov'] == cp['fov_deg']
                assert camera['eye_EN_height'] == cp['eye_EN']+[1.7]
                assert camera['actual_target_world'][0] == cp['target_EN'][0]
                assert camera['actual_target_world'][2] == -cp['target_EN'][1]
                aim=sum(p['stem']['y']+p['target']['h']*.5 for p in row['actual_targets'])/len(row['actual_targets'])
                assert abs(camera['actual_target_world'][1]-aim)<1e-8
                key='camera-'+row['kind']; pose=camera['actual_eye_world']+camera['actual_target_world']+[camera['fov']]
                if key in poses: assert all(abs(x-y)<1e-8 for x,y in zip(poses[key],pose))
                else: poses[key]=pose
            for target in row['actual_targets']:
                assert target['stem']['evergreen'] is True
                t,stem=target['target'],target['stem']
                lot=next(l for l in front_doc['lots'] if l['parcel']==t['parcel'])
                assert t['source_row'] == lot['shrubs'][t['index']]
                assert t['id'] == f"front-yard.{t['parcel']}.shrub.{t['index']}"
                recipe={'globe':'thuja_globe','column':'thuja_column','standard':'standard_ball'}[t['plant']]
                assert t['expected_species'] == stem['species'] == recipe
                assert t['expected_arch'] == stem['arch'] == recipe
                root=[stem['x'],stem['y'],stem['z'],stem['h'],stem['crownW']]
                assert abs(stem['x']-t['e'])<1e-8 and abs(stem['z']+t['n'])<1e-8
                assert abs(stem['h']-t['h'])<1e-8 and abs(stem['crownW']-t['width'])<1e-8
                key='root-'+t['id']
                if key in roots: assert all(abs(x-y)<1e-8 for x,y in zip(roots[key],root))
                else: roots[key]=root
                slots=[s for s in row['visible_target_slots'] if s['target_id']==t['id']]
                assert slots and all(s['matrix']==slots[0]['matrix'] for s in slots)
                assert abs(slots[0]['matrix'][12]-t['e'])<.02 and abs(slots[0]['matrix'][14]+t['n'])<.02
                ring=target['shadow_ring']; shadow_m={'full':70,'balanced':55,'light':28}[row['tier']]
                assert ring['shadow_m'] == shadow_m and ring['hysteresis_m'] == 3
                distance=math.hypot(stem['x']-camera['actual_eye_world'][0],stem['z']-camera['actual_eye_world'][2])
                assert abs(ring['distance_m']-distance)<1e-8
                for slot in slots:
                    shade='-shade-' in slot['batch']; assert slot['cast_shadow'] == shade
                    if distance<=shadow_m: assert shade
                    if distance>shadow_m+3: assert not shade
                for name in ['projected_base','projected_top']:
                    v=target[name]; assert abs(v[0])<1 and abs(v[1])<1 and -1<v[2]<1
            for slot in row['visible_target_slots']:
                assert slot['object_ancestors_visible'] is True and slot['camera_layers_compatible'] is True
                assert slot['material_visible'] is True
                assert slot['geometry_range']['vertexCount'] > 0 and slot['geometry_range']['indexCount'] > 0
                if slot['batch'].endswith('-wood'):
                    assert slot['material_name'] == 'timber-wood'
                    assert slot['green_vertex_count'] is None or slot['green_vertex_count'] == 0
                    assert slot['green_vertex_count'] is not None or slot['retained_color_vertices'] == 0
                else:
                    assert slot['batch'].endswith('-leaves') and slot['alpha_test']==.38 and slot['map_uuid']
                    assert slot['material_name'] == 'timber-leaves'
                    assert slot['leaf_flutter'] == (0 if row['tier']=='light' else 1)
                    if slot['cast_shadow']:
                        assert slot['map_uuid'] == slot['depth_map_uuid'] == slot['distance_map_uuid']
                        assert slot['alpha_test'] == slot['depth_alpha_test'] == slot['distance_alpha_test']
            for retained in [*q['pre_quiet_slots'],*q['baseline_slots'],*q['verification_slots']]:
                if retained['batch'].endswith('-wood'):
                    assert retained['green_vertex_count'] is None or retained['green_vertex_count']==0
            images.append({**im,'view_ledger':ledger_ref,'review':entry,'part':part['part']})
        for row in [invocation['helper'],invocation['driver']]:
            if row['path'] in helper_registry: assert helper_registry[row['path']] == row['sha256']
            helper_registry[row['path']] = row['sha256']
        parts.append({**part,'binding':invocation['binding'],'helper':invocation['helper'],'driver':invocation['driver'],
                      'log':invocation['log'],'source_guard_before':invocation['guard_before'],'source_guard_after':invocation['guard_after']})
    assert seen == expected and len(images) == 27
    assert all(r == snapshot_refs[0] for r in snapshot_refs)
    assert all(r == camera_refs[0] for r in camera_refs) and all(r == interface_refs[0] for r in interface_refs)
    generic_ref = ref(a.generic_state_receipt); generic = read_ref(generic_ref)
    protocol = read_ref(interface_refs[0])
    assert helper_registry[protocol['capture_helper']['path']] == protocol['capture_helper']['sha256']
    assert helper_registry[protocol['driver']['path']] == protocol['driver']['sha256']
    assert ref(__file__) == protocol['qualifier']
    assert generic['schema'] == 'living-flora-final-clipped-state-qualification/v1'
    assert generic['complete'] is True and generic['exit_code'] == 0
    assert generic['files']['source_pin']['sha256'] == source_ref['sha256']
    assert read_ref(generic['files']['source_pin']) == json.loads(Path(source_ref['path']).read_text())
    for field in ['head','tree','pr','branch','base']: assert generic[field] == source[field]
    assert generic['old_receipt_pass_inherited'] is False and generic['browser_launched'] is False
    assert generic['wrapper']['sha256'] == generic['executed_wrapper']['sha256'] == protocol['generic_core_fire_proof']['final_wrapper']['sha256']
    assert generic['original_harness']['sha256'] == '25b9ceb528790390fbee86380dcabbc4bb9b71dbc084bd297f820408c3573b5a'
    assert generic['historical_receipt_not_inherited']['sha256'] == 'f736ba600185c51fdb3e97897a3aba839bb670ed0d8d13dddc7d60d58030c0a1'
    for row in [generic['wrapper'],generic['executed_wrapper'],generic['source_guard_helper'],generic['original_harness'],generic['historical_receipt_not_inherited'],*generic['files'].values()]:
        assert ref(row['path']) == row
    cov = generic['coverage']; assert cov['template_contexts'] == 96
    assert set(cov['habits']) == {'arborvitae','column','globe','standard'} and cov['seeds'] == [1,3866,98765]
    for key in ['all_lod_coarse_close_paths','all4_evergreen_seasons','explicit_deciduous_winter','dead_snag_and_log',
                'stable_partial_cover','no_foliage_coloured_opaque_wood','overlapping_snapshot_disposal',
                'fire_lod_cull_reset_all3_tiers','full_upload_release']: assert cov[key] is True
    raw = read_ref(generic['files']['raw_review']); assert raw['complete'] is True and raw['template_cases'] == 96
    blobs = tree_blobs(source['tree'], [r['path'] for r in generic['primary_inputs']])
    for row in generic['primary_inputs']:
        assert digest(R/row['path']) == row['sha256'] == hashlib.sha256(blobs[row['path']]).hexdigest()
        assert row['actual_head_blob_verified'] is True
    assert ref(SOURCE) == source_ref and load()['head'] == source['head']
    receipt = {'schema':'living-flora-reported-shrub-qualification/v1','complete':True,
               'head':source['head'],'source_tree':source['tree'],'pr':source['pr'],'branch':source['branch'],
               'source_proof':source_ref,'index':index_ref,'snapshot_receipt':snapshot_refs[0],
               'camera_plan':camera_refs[0],'interface':interface_refs[0],'qualifier':ref(__file__),
               'camera_proof_dependencies':list({r['path']:r for r in camera_dependencies}.values()),
               'parts':parts,'images':images,'image_count':27,'viewed_image_count':27,'all_images_actually_viewed':True,
               'generic_state_qualification':generic_ref,'helpers':[{'path':p,'sha256':s}for p,s in helper_registry.items()],
               'coverage':{'cunningham_all2_rows_all4seasons_all3tiers':True,'close_walking_view':True,
                           'quartet_full_light_street_views':True,'standard_full_near_view':True,
                           'quartet_visible_examples_readable_existing_occlusions_recorded':True,
                           'actual_source_plant_and_material_routes':True,'same_root_soil_and_camera_positions':True,
                           'generic_core_fire_lod_reset_and_disposal':True,'programs_and_LOD_quiet':True,
                           'zero_real_errors_original_picture_drain':True},
               'diagnostic_images_reused':False,'main138_protocol_unchanged':True,'original_release_checks_replaced':False,
               'quartet_visual_scope':'Visible street-view column examples, with existing stone/bay occlusions recorded; no claim that all4 are unoccluded.',
               'performance_claim':False,'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    final.write_text(json.dumps(receipt,indent=2)+'\n'); print(json.dumps(ref(final)))


if __name__ == '__main__':
    main()
