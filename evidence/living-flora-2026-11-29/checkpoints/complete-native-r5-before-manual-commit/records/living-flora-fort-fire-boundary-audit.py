"""Read-only source/geometry inventory of the separate 1812 fort-fire condition.

Writes only this task's new external audit JSON/Markdown. No renderer, gate,
browser, network, Git mutation or historical intake is performed.
"""
import datetime
import hashlib
import itertools
import json
import math
import struct
import subprocess
from pathlib import Path

W = Path('/workspace/work')
R = W/'living-flora'
A = R/'chicago/4d'
pin_path = W/'living-flora-candidate-r5-source.json'
pin = json.loads(pin_path.read_text())
inputs = {}


def read(rel):
    p = A/rel
    body = p.read_bytes()
    oid_body = subprocess.check_output(['git', '--no-optional-locks', 'show', pin['candidate_tree']+':chicago/4d/'+rel], cwd=R)
    assert body == oid_body, rel
    inputs['chicago/4d/'+rel] = hashlib.sha256(body).hexdigest()
    return body


def doc(rel):
    return json.loads(read(rel))


def source(rel):
    return read('renderers/web/js/'+rel).decode()


fort = source('fort-fire.js')
main = source('main.js')
stage = source('jaunt-stage.js')
source('buildings.js')
source('angles.js')
for name in ['gardens.js', 'trees.js', 'flora.js', 'street-trees.js', 'city-fire.js']:
    source(name)
read('tools/test_jaunt_stage.mjs')
scene = doc('data/scenes/1812.json')
assert scene['target_date'] == '1812-08-14'
jaunt = doc('data/jaunts/battle-of-fort-dearborn.json')
fire_stops = [s for s in jaunt['stops'] if s.get('stage', {}).get('fire')]
first = next(s for s in fire_stops if s['id'] == 'the-burning')['stage']['fire']
ids = first['burns']+first['stands']
assert len(first['burns']) == 15 and len(first['stands']) == 1 and len(set(ids)) == 16
assert 'onChange = () => {}' in fort and "const PICKET_LIKE = /pickets|palisade|covered_way/;" in fort
all_tellings = []
for name in ['battle-of-fort-dearborn-adults', 'battle-of-fort-dearborn-grades-3-5',
             'battle-of-fort-dearborn-grades-9-10', 'battle-of-fort-dearborn-grades-11-12']:
    d = doc('data/jaunts/'+name+'.json')
    fs = [s for s in d['stops'] if s.get('stage', {}).get('fire')]
    assert len(fs) == len(fire_stops)
    assert all(s['stage']['fire']['burns'] == first['burns'] and s['stage']['fire']['stands'] == first['stands'] for s in fs)
    all_tellings.append(name)


def normalized(v, accessor):
    if not accessor.get('normalized'):
        return v
    kind = accessor['componentType']
    if kind in (5120, 5122):
        return max(-1, v/(127 if kind == 5120 else 32767))
    return v/{5121: 255, 5123: 65535}[kind]


def glb_box(sidecar):
    rel = 'assets/web/'+Path(sidecar['asset']).name
    body = read(rel)
    assert body[:4] == b'glTF'
    count = struct.unpack_from('<I', body, 12)[0]
    g = json.loads(body[20:20+count])
    # These actual 16 assets use only translation/scale at their nodes. Read
    # quantized accessor min/max in the normalized domain, then carry through
    # the published dequantization node and sidecar's exact horizontal placement.
    assert all('rotation' not in n and 'matrix' not in n for n in g['nodes'])
    points = []

    def walk(i, parents):
        node = g['nodes'][i]
        transforms = [node]+parents
        if 'mesh' in node:
            for prim in g['meshes'][node['mesh']]['primitives']:
                acc = g['accessors'][prim['attributes']['POSITION']]
                lo = [normalized(v, acc) for v in acc['min']]
                hi = [normalized(v, acc) for v in acc['max']]
                for pt in itertools.product(*zip(lo, hi)):
                    pt = list(pt)
                    for transform in transforms:
                        scale = transform.get('scale', [1, 1, 1])
                        at = transform.get('translation', [0, 0, 0])
                        pt = [pt[k]*scale[k]+at[k] for k in range(3)]
                    placement = sidecar['placement']
                    yaw = -math.radians(placement.get('rotation_deg', 0))
                    x, _, z = pt
                    points.append((placement['local_e']+math.cos(yaw)*x+math.sin(yaw)*z,
                                   placement['local_n']-(-math.sin(yaw)*x+math.cos(yaw)*z)))
        for child in node.get('children', []):
            walk(child, transforms)

    for i in g['scenes'][g.get('scene', 0)]['nodes']:
        walk(i, [])
    assert points
    lo = [min(p[k] for p in points) for k in range(2)]
    hi = [max(p[k] for p in points) for k in range(2)]
    return {'bounds_enu_m': [lo, hi], 'asset': rel,
            'material_names': [m.get('name') for m in g['materials']]}


volumes = []
for ident in ids:
    d = doc('data/sidecars/1812/'+ident+'.json')
    volumes.append({'id': ident, 'burns': ident in first['burns'], **glb_box(d)})


def point_segment(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    den = dx*dx+dy*dy
    t = min(1, max(0, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/den)) if den else 0
    return math.hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dy)


def inside(p, poly):
    sign = []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        cross = (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
        if abs(cross) > 1e-8:
            sign.append(cross > 0)
    return not sign or all(v == sign[0] for v in sign)


def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def intersects(a, b, c, d):
    return cross(a, b, c)*cross(a, b, d) < 0 and cross(c, d, a)*cross(c, d, b) < 0


def distance(a, b):
    ae, be = list(zip(a, a[1:]+a[:1])), list(zip(b, b[1:]+b[:1]))
    if any(inside(p, b) for p in a) or any(inside(p, a) for p in b):
        return 0
    if any(intersects(*x, *y) for x in ae for y in be):
        return 0
    return min([point_segment(p, *e) for p in a for e in be]
               +[point_segment(p, *e) for p in b for e in ae])


def box_poly(v):
    (x0, n0), (x1, n1) = v['bounds_enu_m']
    return [(x0, n0), (x1, n0), (x1, n1), (x0, n1)]


gardens = doc('data/gardens/1812.json')['gardens']
plots = []
for garden in gardens:
    f, (width, depth) = garden['frame'], garden['size_m']
    polygon = [(f['origin'][0]+u*f['u'][0]+v*f['v'][0], f['origin'][1]+u*f['u'][1]+v*f['v'][1])
               for u, v in [(0, 0), (width, 0), (width, depth), (0, depth)]]
    gaps = [(distance(polygon, box_poly(vol)), vol['id']) for vol in volumes]
    gap, nearest = min(gaps)
    plots.append({'id': garden['id'], 'polygon_enu_m': polygon, 'nearest_fire_target': nearest,
                  'conservative_horizontal_gap_m': gap, 'overlapping_target_ids': [v for d, v in gaps if d == 0]})
assert len(plots) == 14 and all(not row['overlapping_target_ids'] for row in plots)
manifest = doc('data/flora/index.json')
stems = []
for entry in manifest.get('plantings', []):
    if 'scenes' in entry and '1812' not in list(map(str, entry['scenes'])):
        continue
    planting = doc('data/flora/'+entry['file'])
    for stem in planting.get('stems', []):
        point = stem['at_local_enu_m']
        gaps = [(min(point_segment(point, a, b) for a, b in zip(box_poly(v), box_poly(v)[1:]+box_poly(v)[:1]))
                 if not inside(point, box_poly(v)) else 0, v['id']) for v in volumes]
        gap, nearest = min(gaps)
        stems.append({'id': stem['id'], 'planting': entry['id'], 'at_local_enu_m': point,
                      'nearest_fire_target': nearest, 'horizontal_gap_m': gap})

out = {'complete_read_only_audit': True, 'candidate_tree': pin['candidate_tree'],
       'head_before_commit': pin['head_before_commit'],
       'candidate_pin_sha256': hashlib.sha256(pin_path.read_bytes()).hexdigest(),
       'source_inputs_sha256': inputs, 'default_scene_date': scene['target_date'],
       'separate_fort_fire_stops': [{'id': s['id'], 'date': s['date'], 'start_s': s['stage']['fire'].get('start_s', 0)} for s in fire_stops],
       'equivalent_other_tellings': all_tellings,
       'fire_targets': volumes, 'garden_plots': plots, 'explicit_1812_planting_stems': stems,
       'all14_garden_plots_outside_authored_target_envelopes': True,
       'minimum_plot_gap_m': min(p['conservative_horizontal_gap_m'] for p in plots),
       'engine_boundary': 'Only named structures/building instances plus explicit gates/hung doors are charred, collapsed and restored. No garden/tree/flora scorch callback is wired into createFortFire in main.js.',
       'uncertainty': ['Horizontal published-accessor envelope analysis only; no GPU/current camera visibility or runtime piece census was performed.',
                       'Flame cards, drifting smoke and glow are visual effects, not a general vegetation heat field. Their visual overlap is not a burn-fate ruling.',
                       'Procedurally dealt zone grass/shrubs/timber were not re-censused. Explicit planted stems are listed separately.',
                       'No historical source intake, crop-fate inference or survival/burning claim follows from this spatial test.'],
       'backlog': 'Include the separate 16 August 1812 fort-fire condition in the flora coverage matrix. A later bounded audit may decide whether a reconstructed local exposure/scorch model is warranted for procedural plants; obtain evidence or declare reconstruction before assigning any crop/tree fate. No garden purge or new planting is justified by this check.',
       'app_E_ref_index_network_browser_changes': False, 'native_run': False,
       'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
json_path = W/'living-flora-fort-fire-boundary-audit.json'
assert not json_path.exists()
json_path.write_text(json.dumps(out, indent=2)+'\n')
nearest_plot = min(plots, key=lambda p: p['conservative_horizontal_gap_m'])
body = f"""# Separate 1812 fort-fire vegetation condition

Source-bound read-only supplement for candidate `{pin['candidate_tree']}`. Inputs and exact SHA-256 hashes are retained in `living-flora-fort-fire-boundary-audit.json`.

The default 1812 scene is **14 August**. The fort-fire condition is a separate **16 August** jaunt state (`the-burning`, `war-party`, `ouilmette`) in the principal telling and four variants. It shares fire drawing primitives with the 1871 engine, but its burn controller and affected objects are separate.

`fort-fire.js:569` takes a named `fire.burns`/`fire.stands` list: 15 burn targets and one standing magazine. It reads their building batch instances, darkens/collapses those pieces, draws local heaps/flames/smoke, and restores the pieces when the stage is released. `main.js:7114` hands it buildings, fort gates and hung doors. It passes no vegetation callback. `jaunt-stage.js:432` starts it and teardown clears it. The 1871 `streetTrees.setBurnt` subscription at `main.js:3050` belongs to the separate city-fire engine. No general heat or scorch field connects the 1812 fort controller to crops, trees, shrubs or grasses.

All **14 actual garden plot polygons** lie outside the horizontal envelopes of the 16 authored fort-fire target assets. The closest plot is `{nearest_plot['id']}`, {nearest_plot['conservative_horizontal_gap_m']:.3f} m from `{nearest_plot['nearest_fire_target']}`. These envelopes use each actual compressed published GLB's normalized accessor bounds, its dequantization nodes and the committed sidecar placement; vertical terrain offsets are irrelevant to the horizontal non-overlap. Full flame cards, drifting smoke and glow are not these geometry envelopes and are not a crop-exposure model. Explicit 1812 planting stems are inventoried separately; procedural zone vegetation was not re-censused.

Verified here: source wiring, dated condition separation, affected-object lists, garden-envelope non-overlap and exact input hashes. Existing `test_jaunt_stage.mjs:291` covers jaunt start/torch/ignite/replay/release with a stub controller; it does not certify living-flora burn response or real rendered geometry. This audit ran no tests or browser. No existing Native or visual result is expanded by it.

Unresolved boundary: procedural plants near a staged fort fire have no modeled scorch response. Record that boundary for a later evidence-bounded exposure pass. Nearby burning architecture does **not** establish that any garden or crop burned, nor that one survived. No historical intake, fate claim, crop removal, changed placement or implementation is authorized by this supplement alone.
"""
md_path = W/'living-flora-fort-fire-boundary-audit.md'
assert not md_path.exists()
md_path.write_text(body)
print(json.dumps({'audit': str(json_path), 'note': str(md_path), 'plots': len(plots),
                  'minimum_plot_gap_m': out['minimum_plot_gap_m'], 'explicit_stems': len(stems)}))
