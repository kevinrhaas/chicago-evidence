"""Fresh K13 ray proof on actual final geometry; import/preparation is inert.

Preserved v2 supplies framing/ranking proposals only. Actual final committed
master/web/sidecar bytes determine support, triangle targets and opaque rays.
This never renders, publishes, edits app/index/refs or asserts a visual pass.
"""
import argparse
import datetime
import hashlib
import json
import math
import re
import struct
from pathlib import Path

from living_flora_source import A, R, SOURCE, W, git, load

SCHEMA = 'living-flora-k13-final-geometry-camera-proof/v1'
OLD_SCHEMA = 'living-flora-k13-camera-revalidation/v1'
BASELINE_SHA = '8b08d59af9df3a8e9550b00da9a6321b1df343df5b95e2a5b88421ece4f63d3f'
ID = 'pullman_glasshouse_1800_calumet_pavilion'
ASSET = f'{ID}__as_standing_1904.glb'
SIDECAR = f'chicago/4d/data/sidecars/1904/{ID}.json'
FIELDS = ('id', 'phase', 'archetype', 'asset', 'scene', 'target_date',
          'placement', 'footprint', 'attributes.conservatory.value')


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def external(value):
    path = Path(value)
    assert path.is_absolute()
    path = path.resolve(strict=True)
    assert path.is_file() and path.is_relative_to(W) and not path.is_relative_to(R)
    assert not path.is_relative_to(W/'chicago-evidence')
    return path


def selected(document):
    result = {}
    for field in FIELDS:
        value = document
        for key in field.split('.'):
            value = value[key]
        result[field] = value
    return result


def glb(raw):
    assert raw[:4] == b'glTF' and struct.unpack_from('<II', raw, 4) == (2, len(raw))
    chunks = {}; offset = 12
    while offset < len(raw):
        length, kind = struct.unpack_from('<II', raw, offset); offset += 8
        assert kind not in chunks and offset+length <= len(raw)
        chunks[kind] = raw[offset:offset+length]; offset += length
    assert offset == len(raw) and 0x4E4F534A in chunks and 0x004E4942 in chunks
    return json.loads(chunks[0x4E4F534A]), chunks[0x004E4942]


def one_node(document, master=False):
    scene = document['scenes'][document.get('scene', 0)]
    assert len(scene['nodes']) == 1 and len(document['meshes']) == 1
    node = document['nodes'][scene['nodes'][0]]
    assert node['mesh'] == 0 and not node.get('children')
    if master:
        assert node.get('translation', [0, 0, 0]) == [0, 0, 0]
        assert node.get('rotation', [0, 0, 0, 1]) == [0, 0, 0, 1]
        assert node.get('scale', [1, 1, 1]) == [1, 1, 1]
        assert node.get('matrix', [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]) == [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
    return node


def accessor(document, binary, index):
    access = document['accessors'][index]; assert not access.get('sparse') and not access.get('normalized')
    view = document['bufferViews'][access['bufferView']]
    assert view.get('buffer', 0) == 0 and not view.get('extensions')
    fmt = {5126: 'f', 5125: 'I', 5123: 'H'}[access['componentType']]
    width = {'VEC3': 3, 'SCALAR': 1}[access['type']]
    size = struct.calcsize('<'+fmt*width); stride = view.get('byteStride', size)
    start = view.get('byteOffset', 0)+access.get('byteOffset', 0)
    assert stride >= size and start+(access['count']-1)*stride+size <= len(binary)
    return [struct.unpack_from('<'+fmt*width, binary, start+i*stride) for i in range(access['count'])]


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def triangles(document, binary):
    result = []
    for primitive_index, primitive in enumerate(document['meshes'][0]['primitives']):
        assert primitive.get('mode', 4) == 4
        positions = accessor(document, binary, primitive['attributes']['POSITION'])
        indices = [value[0] for value in accessor(document, binary, primitive['indices'])]
        assert len(indices) % 3 == 0
        material_index = primitive['material']; material = document['materials'][material_index]
        for offset in range(0, len(indices), 3):
            ids = indices[offset:offset+3]; points = [positions[i] for i in ids]
            assert all(math.isfinite(v) for point in points for v in point)
            normal = cross(sub(points[1], points[0]), sub(points[2], points[0]))
            magnitude = math.sqrt(dot(normal, normal))
            if magnitude < 1e-10:
                continue
            result.append({'primitive_index': primitive_index, 'triangle_index': offset//3,
                           'vertex_indices': ids, 'points': [list(p) for p in points],
                           'material_index': material_index, 'material': material['name'],
                           'alpha_mode': material.get('alphaMode', 'OPAQUE'), 'double_sided': bool(material.get('doubleSided')),
                           'normal': [v/magnitude for v in normal],
                           'centre': [sum(p[j] for p in points)/3 for j in range(3)]})
    return result


def ray_hit(eye, target, opaque, endpoint_margin=0.02):
    ray = sub(target, eye); length = math.sqrt(dot(ray, ray)); assert length > 0.05
    ray = tuple(v/length for v in ray); nearest = None
    for triangle in opaque:
        a, b, c = triangle['points']; e1, e2 = sub(b, a), sub(c, a)
        p = cross(ray, e2); det = dot(e1, p)
        if (abs(det) < 1e-8 if triangle['double_sided'] else det < 1e-8):
            continue
        inv = 1/det; t = sub(eye, a); u = dot(t, p)*inv
        if u < 0 or u > 1:
            continue
        q = cross(t, e1); v = dot(ray, q)*inv
        if v < 0 or u+v > 1:
            continue
        distance = dot(e2, q)*inv
        if 0.001 < distance < length-endpoint_margin and (nearest is None or distance < nearest['distance_m']):
            nearest = {'distance_m': distance, 'point': [eye[j]+ray[j]*distance for j in range(3)],
                       'material': triangle['material'], 'material_index': triangle['material_index'],
                       'primitive_index': triangle['primitive_index'], 'triangle_index': triangle['triangle_index'],
                       'normal': triangle['normal'], 'triangle': triangle['points']}
    return nearest


def support_at(opaque, x, z, expected):
    found = []
    for triangle in opaque:
        if triangle['material'] != 'k13_stone' or triangle['normal'][1] < 0.99:
            continue
        a, b, c = triangle['points']
        denominator = (b[2]-c[2])*(a[0]-c[0])+(c[0]-b[0])*(a[2]-c[2])
        if abs(denominator) < 1e-10:
            continue
        wa = ((b[2]-c[2])*(x-c[0])+(c[0]-b[0])*(z-c[2]))/denominator
        wb = ((c[2]-a[2])*(x-c[0])+(a[0]-c[0])*(z-c[2]))/denominator; wc = 1-wa-wb
        if min(wa, wb, wc) < -1e-7:
            continue
        height = wa*a[1]+wb*b[1]+wc*c[1]
        if abs(height-expected) <= 0.03:
            found.append({'point': [x, height, z], 'triangle': triangle['points'],
                          'normal': triangle['normal'], 'material': triangle['material'],
                          'primitive_index': triangle['primitive_index'], 'triangle_index': triangle['triangle_index']})
    assert found, 'No actual solid podium support at the proposed indoor camera; new camera analysis required'
    return max(found, key=lambda row: row['point'][1])


def choose_target(candidates, guide, eye, opaque):
    candidates.sort(key=lambda t: (dot(sub(t['centre'], guide), sub(t['centre'], guide)), t['primitive_index'], t['triangle_index']))
    assert candidates, 'No actual candidate surface satisfies the camera constraints'
    for attempt, triangle in enumerate(candidates[:64], 1):
        if ray_hit(eye, triangle['centre'], opaque) is None:
            return {**triangle, 'candidate_count': len(candidates), 'candidates_tested': attempt}
    raise AssertionError('No clear actual target within64 proposed surface candidates; new camera analysis required')


def camera(name, eye, target, placement, opaque):
    theta = -math.radians(placement['rotation_deg']); cosine, sine = math.cos(theta), math.sin(theta)
    def enu(point):
        x, y, z = point
        return [placement['local_e']+cosine*x+sine*z, placement['local_n']+sine*x-cosine*z, y]
    e, t = enu(eye), enu(target)
    blocker = ray_hit(eye, target, opaque)
    assert blocker is None, (name, 'Actual opaque surface blocks the proposed ray', blocker)
    return {'id': name, 'master_local_eye_xyz': eye, 'master_local_target_xyz': target,
            'eye_enu_E_N_height_above_placement_anchor': e, 'target_enu_E_N_height_above_placement_anchor': t,
            'yaw_deg': math.degrees(math.atan2(t[0]-e[0], t[1]-e[1])),
            'pitch_deg': math.degrees(math.atan2(t[2]-e[2], math.hypot(t[0]-e[0], t[1]-e[1]))),
            'same_asset_front_facing_opaque_blocker': blocker}


def derive_fresh(auth, baseline_path):
    baseline_path = external(baseline_path); assert digest(baseline_path) == BASELINE_SHA
    prior = json.loads(baseline_path.read_text()); assert prior['structure_id'] == ID
    sidecar_path = R/SIDECAR; master_path = A/'assets/gltf'/ASSET; web_path = A/'assets/web'/ASSET
    inputs = {path: path.read_bytes() for path in (sidecar_path, master_path, web_path)}
    for path, raw in inputs.items():
        assert raw == git('show', auth['head']+':'+path.relative_to(R).as_posix()), ('Actual final committed bytes required', str(path))
    sidecar = json.loads(inputs[sidecar_path]); assert sidecar['id'] == ID and sidecar['phase'] == 'as_standing_1904'
    assert sidecar['archetype'] == 'k13_conservatories' and sidecar['asset'] == 'gltf/'+ASSET
    master, binary = glb(inputs[master_path]); web, _ = glb(inputs[web_path])
    master_node = one_node(master, master=True); web_node = one_node(web)
    for document in (master, web):
        matches = [i for i, m in enumerate(document['materials']) if m.get('name') == 'k13_foliage']
        assert matches == [7], 'The actual final K13 foliage must retain the reviewed material7 role'
        material = document['materials'][7]
        assert material.get('alphaMode', 'OPAQUE') == 'OPAQUE' and not material.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        colour = material['pbrMetallicRoughness']['baseColorFactor']
        assert colour[1] > colour[0] and colour[1] > colour[2], 'Actual role7 foliage has a green source albedo'
    all_triangles = triangles(master, binary); opaque = [t for t in all_triangles if t['alpha_mode'] != 'BLEND']
    value = sidecar['attributes']['conservatory']['value']; podium = value['pavilion']['podium_m']
    old_cameras = {c['id']: c for c in prior['cameras']}
    old_eye = old_cameras['conservatory-indoor']['master_local_eye_xyz']
    support = support_at(opaque, old_eye[0], old_eye[2], podium)
    inside_eye = [old_eye[0], support['point'][1]+1.7, old_eye[2]]
    guide = prior['plant_target']['master_local_xyz']
    leaves = [t for t in all_triangles if t['material_index'] == 7 and t['normal'][1] > 0.25
              and t['centre'][1] > support['point'][1]+0.5 and dot(t['normal'], sub(inside_eye, t['centre'])) > 0
              and dot(sub(t['centre'], guide), sub(t['centre'], guide)) <= 4]
    plant = choose_target(leaves, guide, inside_eye, opaque)
    roof_eye = old_cameras['conservatory-roof-detail']['master_local_eye_xyz']
    roof_guide = prior['outdoor_roof_control']['master_local_xyz']
    roofs = [t for t in all_triangles if t['material'] == 'k13_glass_sky' and t['normal'][1] > 0.65
             and dot(t['normal'], sub(roof_eye, t['centre'])) > 0
             and dot(sub(t['centre'], roof_guide), sub(t['centre'], roof_guide)) <= 4]
    roof = choose_target(roofs, roof_guide, roof_eye, opaque)
    outside_eye = old_cameras['conservatory-outdoor']['master_local_eye_xyz']
    outside_guide = old_cameras['conservatory-outdoor']['master_local_target_xyz']
    outside_surface = ray_hit(outside_eye, outside_guide, opaque, endpoint_margin=-0.02)
    assert outside_surface is not None, 'Context aim must terminate at a real current opaque surface'
    cameras = [camera('conservatory-indoor', inside_eye, plant['centre'], sidecar['placement'], opaque),
               camera('conservatory-outdoor', outside_eye, outside_surface['point'], sidecar['placement'], opaque),
               camera('conservatory-roof-detail', roof_eye, roof['centre'], sidecar['placement'], opaque)]
    source_sha = digest(SOURCE); source = json.loads(SOURCE.read_text())
    assert source['head'] == auth['head'] and source['tree'] == auth['tree']
    helper = Path(__file__).resolve()
    result = {'schema': SCHEMA, 'version': 3, 'complete': True,
              'proof_kind': 'fresh-ray-solve-on-actual-final-geometry', 'head': auth['head'], 'source_tree': auth['tree'],
              'source_proof': {'path': str(SOURCE), 'sha256': source_sha},
              'baseline_proof': {'path': str(baseline_path), 'sha256': BASELINE_SHA,
                                 'source_tree': prior['source_pin']['candidate_tree'],
                                 'role': 'Preserved prior framing/ranking proposal only; no unchanged geometry or visibility claim'},
              'revalidation_helper': {'path': str(helper), 'sha256': digest(helper), 'kind': 'fresh-final-geometry-solve-and-verify'},
              'structure_id': ID, 'phase': sidecar['phase'], 'archetype': sidecar['archetype'],
              'sidecar': {'path': str(sidecar_path), 'source': SIDECAR, 'sha256': digest(sidecar_path),
                          'compared_fields': list(FIELDS), 'relevant_inputs': selected(sidecar)},
              'master': {'path': str(master_path), 'source': master_path.relative_to(R).as_posix(), 'sha256': digest(master_path), 'node': master_node},
              'web': {'path': str(web_path), 'source': web_path.relative_to(R).as_posix(), 'sha256': digest(web_path), 'node': web_node},
              'asset_bytes_changed_from_v2': {'master': digest(master_path) != prior['master']['sha256'],
                                             'web': digest(web_path) != prior['web']['sha256'],
                                             'sidecar': digest(sidecar_path) != prior['sidecar_sha256']},
              'foliage_role': {'material_index': 7, 'material_name': 'k13_foliage',
                               'master_material': master['materials'][7], 'web_material': web['materials'][7]},
              'solid_camera_support': support, 'sidecar_podium_m': podium,
              'plant_target': {'master_local_xyz': plant['centre'], 'material': 'k13_foliage', 'role': 'actual_frond_triangle', 'surface': plant},
              'outdoor_roof_control': {'master_local_xyz': roof['centre'], 'material': roof['material'], 'surface': roof},
              'outdoor_context_target': outside_surface, 'cameras': cameras,
              'ray_test': {'actual_master_triangles': len(all_triangles), 'opaque_or_mask_triangles': len(opaque),
                           'blend_triangles_excluded': len(all_triangles)-len(opaque), 'minimum_hit_distance_m': 0.001, 'endpoint_margin_m': 0.02,
                           'all_three_actual_target_rays_clear': True, 'target_backfaces_refused': True},
              'fresh_rays_computed_from_actual_geometry': True, 'unchanged_geometry_claimed': False,
              'camera_rays_copied_unchanged': False, 'runtime_placement_must_be_measured': True,
              'browser_or_gpu_render_performed': False, 'visual_pass_claimed': False, 'publication_qualified': False,
              'camera_application': 'Master local eye and actual surface targets through actual buildings.matrixOf(id); no web dequantization or per-point terrain addition.',
              'indoor_eye_basis': '1.7m above the actual current opaque podium triangle, independently matching current sidecar podium height. No navigable entry-route claim.',
              'scope': 'Exact K13 original material7 k13_foliage shelter behavior only; no general indoor floors/benches or other sheltered vegetation claim.',
              'visibility_limits': 'Actual current master opaque/MASK triangles only, with current material sidedness. BLEND glass and all other scene objects excluded. Fresh final images must establish framing, other-scene occlusion, clipping and rendered seasonal treatment.'}
    assert digest(baseline_path) == BASELINE_SHA and digest(SOURCE) == source_sha
    for path, raw in inputs.items():
        assert path.read_bytes() == raw, ('Input changed during fresh ray solve', str(path))
    return result


def verify_camera_proof(path, auth):
    path = external(path); proof = json.loads(path.read_text())
    if proof['schema'] == OLD_SCHEMA:
        from revalidate_living_flora_k13_cameras import verify_revalidation
        return verify_revalidation(path, auth)
    assert proof['schema'] == SCHEMA and proof['version'] == 3 and proof['complete'] is True
    expected = derive_fresh(auth, proof['baseline_proof']['path'])
    for key, value in expected.items():
        assert proof[key] == value, ('Fresh final-geometry proof mismatch', key)
    when = datetime.datetime.fromisoformat(proof['created_utc'].replace('Z', '+00:00')); assert when.tzinfo is not None
    return proof


def dependencies(proof):
    rows = [{key: proof[name][key] for key in ('path', 'sha256')} for name in ('baseline_proof', 'revalidation_helper')]
    helper = Path(__file__).resolve()
    if not any(Path(row['path']).resolve() == helper for row in rows):
        rows.append({'path': str(helper), 'sha256': digest(helper)})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--head', required=True); parser.add_argument('--tree', required=True)
    parser.add_argument('--baseline-proof', required=True); parser.add_argument('--out', required=True)
    args = parser.parse_args(); assert re.fullmatch(r'[a-f0-9]{40}', args.head) and re.fullmatch(r'[a-f0-9]{40}', args.tree)
    out = Path(args.out); assert out.is_absolute() and out.parent.resolve().is_relative_to(W)
    assert not out.is_relative_to(R) and not out.is_relative_to(W/'chicago-evidence')
    assert not out.exists() and not out.is_symlink(), 'Fresh actual-geometry v3 path required; preserve prior proofs'
    auth = load(); assert auth['head'] == args.head and auth['tree'] == args.tree
    result = derive_fresh(auth, args.baseline_proof); result['created_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    assert load() == auth
    with out.open('x') as stream:
        json.dump(result, stream, indent=2); stream.write('\n')
    print(json.dumps({'path': str(out), 'sha256': digest(out), 'head': auth['head'], 'source_tree': auth['tree'],
                      'fresh_geometry_math_complete': True, 'visual_pass_claimed': False, 'browser_executed': False}), flush=True)


if __name__ == '__main__':
    main()
