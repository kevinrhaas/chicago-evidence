#!/usr/bin/env python3
"""Read actual K13 GLB geometry and propose source-derived cameras; no rendering."""
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import struct

WORK = Path('/workspace/work')
ROOT = WORK / 'living-flora/chicago/4d'
ID = 'pullman_glasshouse_1800_calumet_pavilion'
PHASE = 'as_standing_1904'


def glb(path):
    raw = path.read_bytes()
    length = struct.unpack_from('<I', raw, 12)[0]
    return json.loads(raw[20:20 + length]), raw[28 + length:], raw


master = ROOT / f'assets/gltf/{ID}__{PHASE}.glb'
web = ROOT / f'assets/web/{ID}__{PHASE}.glb'
doc, binary, master_bytes = glb(master)
web_doc, _, web_bytes = glb(web)
sidecar_path = ROOT / f'data/sidecars/1904/{ID}.json'
sidecar_bytes = sidecar_path.read_bytes()
sidecar = json.loads(sidecar_bytes)
placement = sidecar['placement']
theta = -math.radians(placement['rotation_deg'])
cosine, sine = math.cos(theta), math.sin(theta)


def accessor(index):
    a = doc['accessors'][index]
    v = doc['bufferViews'][a['bufferView']]
    fmt = {5126: 'f', 5125: 'I', 5123: 'H'}[a['componentType']]
    count = {'VEC3': 3, 'SCALAR': 1}[a['type']]
    stride = v.get('byteStride', struct.calcsize('<' + fmt * count))
    offset = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return [struct.unpack_from('<' + fmt * count, binary, offset + i * stride)
            for i in range(a['count'])]


triangles, leaves = [], []
for primitive in doc['meshes'][0]['primitives']:
    positions = accessor(primitive['attributes']['POSITION'])
    indices = [x[0] for x in accessor(primitive['indices'])]
    material = doc['materials'][primitive['material']]
    if material['name'] == 'k13_foliage':
        leaves = list(zip(positions, accessor(primitive['attributes']['NORMAL'])))
    if material.get('alphaMode') != 'BLEND':
        triangles.extend((positions[indices[i]], positions[indices[i + 1]],
                          positions[indices[i + 2]], material['name'])
                         for i in range(0, len(indices), 3))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def opaque_blocker(eye, target):
    ray = sub(target, eye)
    length = math.sqrt(dot(ray, ray))
    ray = tuple(x / length for x in ray)
    nearest = None
    for a, b, c, material in triangles:
        e1, e2 = sub(b, a), sub(c, a)
        p = cross(ray, e2)
        det = dot(e1, p)
        if det < 1e-8:
            continue
        inv = 1 / det
        t = sub(eye, a)
        u = dot(t, p) * inv
        if u < 0 or u > 1:
            continue
        q = cross(t, e1)
        v = dot(ray, q) * inv
        if v < 0 or u + v > 1:
            continue
        distance = dot(e2, q) * inv
        if 0.001 < distance < length - 0.02 and (nearest is None or distance < nearest['distance_m']):
            nearest = {'distance_m': distance, 'material': material}
    return nearest


def enu(local):
    x, y, z = local
    return [placement['local_e'] + cosine * x + sine * z,
            placement['local_n'] + sine * x - cosine * z, y]


def camera(name, eye, target):
    e, t = enu(eye), enu(target)
    return {'id': name, 'master_local_eye_xyz': eye, 'master_local_target_xyz': target,
            'eye_enu_E_N_height_above_placement_anchor': e,
            'target_enu_E_N_height_above_placement_anchor': t,
            'yaw_deg': math.degrees(math.atan2(t[0] - e[0], t[1] - e[1])),
            'pitch_deg': math.degrees(math.atan2(t[2] - e[2], math.hypot(t[0] - e[0], t[1] - e[1]))),
            'same_asset_front_facing_opaque_blocker': opaque_blocker(eye, target)}


plant = [1.2971899509429932, 4.509659767150879, 1.13100004196167]
vertex, normal = next((i, n) for i, (p, n) in enumerate(leaves)
                      if list(p) == plant and n[1] > 0.8)
roof_eye = [-12.0, 1.7, 4.171]
roof_candidates = []
for a, b, c, material in triangles:
    if material != 'k13_glass_sky':
        continue
    centre = [sum(v[j] for v in (a, b, c)) / 3 for j in range(3)]
    normal = cross(sub(b, a), sub(c, a))
    magnitude = math.sqrt(dot(normal, normal))
    if magnitude < 1e-8:
        continue
    normal = tuple(v / magnitude for v in normal)
    if (2.5 < centre[0] < 4.0 and centre[1] > 10 and abs(centre[2] - 4.171) < 1.0
            and normal[1] > 0.65 and dot(normal, sub(roof_eye, centre)) > 0):
        roof_candidates.append((centre, normal, (a, b, c)))
roof_candidates.sort(key=lambda row: sum((x - y) ** 2 for x, y in zip(row[0], [3.4, 12, 4.7])))
roof, roof_normal, roof_triangle = next(row for row in roof_candidates
                                       if opaque_blocker(roof_eye, row[0]) is None)
cameras = [camera('conservatory-indoor', [4.2, 4.0, 3.0], plant),
           camera('conservatory-outdoor', [-14.0, 1.7, 4.171], [4.5, 5.4, 4.171]),
           camera('conservatory-roof-detail', roof_eye, roof)]
assert cameras[0]['same_asset_front_facing_opaque_blocker'] is None
assert cameras[2]['same_asset_front_facing_opaque_blocker'] is None
result = {
    'kind': 'read-only actual GLB geometry and camera derivation',
    'source_pin': json.loads((WORK / 'living-flora-candidate-r5-source.json').read_bytes()),
    'structure_id': ID, 'phase': PHASE, 'sidecar': str(sidecar_path),
    'sidecar_sha256': hashlib.sha256(sidecar_bytes).hexdigest(),
    'archetype': sidecar['archetype'], 'placement': placement,
    'master': {'path': str(master), 'sha256': hashlib.sha256(master_bytes).hexdigest(), 'node': doc['nodes'][0]},
    'web': {'path': str(web), 'sha256': hashlib.sha256(web_bytes).hexdigest(), 'node': web_doc['nodes'][0]},
    'plant_target': {'master_foliage_vertex': vertex, 'master_local_xyz': plant, 'normal': normal,
                     'role': 'palm_frond', 'material': 'k13_foliage'},
    'outdoor_roof_control': {'master_local_xyz': roof, 'material': 'k13_glass_sky',
                             'normal': roof_normal, 'master_triangle': roof_triangle,
                             'point_basis': 'actual triangle centroid between ribs, not a rib-covered boundary vertex'},
    'cameras': cameras,
    'camera_application': 'Apply master local xyz using __chicago4d.buildings.matrixOf(id). This includes actual terrain anchor. Do not apply web dequantization again and do not add a separate terrain height per target.',
    'indoor_eye_basis': '1.7m above the actual 2.3m podium top, not 4m above a floor at zero. This is a camera proposal, not proof of a navigable route into the building.',
    'r5_material_observability': "building batches material.userData.seasonExposure === 'sheltered-foliage'; material remains named merged, separated by materialKey and patchSeason exemption",
    'scope': 'Only K13 foliage is exempted in R5. Floors, benches, roofs and steps are not sheltered by that narrow patch.',
    'visibility_limits': 'Segment check uses this master asset opaque front-facing triangles only. BLEND glass and all other scene objects are excluded. Final browser images must establish framing, clipping, actual surface visibility, terrain clearance and correct rendered treatment.',
    'browser_or_gpu_render_performed': False, 'post_fix_visual_pass_claimed': False,
    'app_or_index_modified': False, 'created_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
}
print(json.dumps(result, indent=2))
