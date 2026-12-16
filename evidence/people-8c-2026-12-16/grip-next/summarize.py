# SPDX-License-Identifier: GPL-3.0-or-later
"""Check both the contact interval and every frame before and after it."""
from pathlib import Path
from collections import defaultdict
import json, math, sys
d=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
out={}
def rows(name):
    result=list(map(json.loads,(d/name).open()))
    # Two sidesaddle cases repeat each asset/tack label in the stock fixture.
    # Preserve each pass independently, even if their numbers agree.
    seen=defaultdict(int)
    for x in result:
        if 'asset' in x and 'frame' in x:
            k=x['asset'],x['yt'],x['s'],x['frame'],x.get('name','skin')
            seen[k]+=1
            x['repeat']=seen[k]
    return result
def p95(values):
    return sorted(values)[math.ceil(.95*len(values))-1]
def key(x):
    return x['asset'],x['yt'],x['s'],x['frame'],x['repeat']
def summarize(lod):
    wrists=rows(f'wrist-{lod}.jsonl')
    raw=rows(f'original-{lod}.jsonl')
    coach=rows(f'final-{lod}.jsonl')
    current=rows(f'bare-{lod}.jsonl')+coach
    assert len(wrists)==47*121*2 and len(current)==48*121*2
    assert len(set(key(x) for x in wrists))==len(wrists)
    assert all(x['lod']==lod for x in wrists)
    for i in range(0,len(wrists),242):
        block=wrists[i:i+242]
        assert len({(x['asset'],x['yt'],x['repeat']) for x in block})==1
        assert [(x['frame'],x['s']) for x in block]==[(j,k) for j in range(121) for k in ['l','r']]
    assert {key(x) for x in current}==set(map(key,wrists))
    assert all(0<=x['frame']<=120 and x['lod']==lod for x in current)
    assert len({x['asset'] for x in current})==19
    assert {x['s'] for x in wrists}=={'l','r'}
    assert min(x['inward'] for x in wrists)>0
    assert max(x['turn'] for x in wrists)<5 and max(x['step'] for x in wrists)<15
    assert max(x['wristError'] for x in wrists)<.1 and not any(x['short'] for x in wrists)
    assert all(x['bend']>85 for x in wrists if x['close']==1)
    assert all(x['bend']<1 for x in wrists if x['close']==0)
    assert not any(x['tips'] or x['thumb'] or x['crossings'] or sum(x['pairs']) for x in current)
    contact=[x for x in current if x['reach']==1]
    held=[x for x in current if x['close']==1]
    assert len(contact)==81*2*48 and len(held)==45*2*48
    assert all(x['palmCount'] and x['gap'] is not None and x['fingerGap'] is not None for x in current)
    assert max(x['gap'] for x in contact)<10 and max(x['fingerGap'] for x in held)<10
    assert all(x['gap']>50 for x in current if x['frame'] in [0,120])
    gloved=lambda seq: {key(x):x for x in seq if x['name']=='accessory__white_cotton_gloves'}
    before=gloved(raw); after=gloved(coach)
    assert len(after)==242 and after.keys()==before.keys()
    added={k:set(map(tuple,r['intersections']))-set(map(tuple,before[k]['intersections'])) for k,r in after.items()}
    assert all(sum(r['pairs'][2:])>0 and not sum(r['pairs'][:2]) for r in before.values())
    assert all(r['self']==len(r['intersections']) for r in [*before.values(),*after.values()])
    assert not any(added.values()),'New non-adjacent glove face crossings'
    fit,proof=rows(f'final-{lod}.err')
    assert fit['flips']==0 and len(proof['closed'])==2 and len(proof['culled'])==1
    assert min(x['fingertipMargin'] for x in proof['closed'])>0
    # A second run reads only wrist transforms. Require the same wrist motion.
    motion={key(x):x for x in wrists}
    assert all(abs(x['step']-motion[key(x)]['step'])<1e-6 for x in current)
    per_palm=defaultdict(list)
    for x in current:
        per_palm[x['asset'],x['s'],x['name']].append(x)
    by_side=[]
    for (asset,side,name),samples in sorted(per_palm.items()):
        active=[x for x in samples if x['reach']==1]
        by_side.append(dict(asset=asset,side=side,surface=name,triangles=min(x['palmCount'] for x in samples),
         max_contact_mm=max(x['gap'] for x in active),
         outside_10mm=sorted(set(x['frame'] for x in samples if x['gap']>=10))))
    return dict(cases=47,assets=19,wrist_samples=len(wrists),surface_samples=len(current),
        max_wrist_step_mm=max(x['step'] for x in wrists),max_hand_turn_degrees=max(x['turn'] for x in wrists),
        min_inward_dot=min(x['inward'] for x in wrists),max_wrist_target_error_mm=max(x['wristError'] for x in wrists),
        all_frames_p95_palm_mm=p95([x['gap'] for x in current]),
        contact_surface_samples=len(contact),p95_contact_mm=p95([x['gap'] for x in contact]),
        max_contact_mm=max(x['gap'] for x in contact),unsupported_contact_count=sum(x['gap']>=10 for x in contact),
        open_frames_finger_gap_above_10mm=sorted(set(x['frame'] for x in contact if x['fingerGap']>=10)),
        held_max_finger_gap_mm=max(x['fingerGap'] for x in held),
        min_approx_finger_gap_mm=min(x['fingerGap'] for x in current),
        sampled_strap_crossings=0,sampled_adjacent_finger_crossings=0,
        glove_control=dict(adjacent_positive=sum(bool(sum(x['pairs'])) for x in before.values()),
         thumb_positive=sum(bool(x['thumb']) for x in before.values()),strap_positive=sum(bool(x['crossings']) for x in before.values())),
        glove_max_shift_mm=fit['displacement']*1000,glove_min_area_ratio=fit['minArea'],glove_min_normal_dot=fit['minCos'],
        glove_tip_margin_mm=min(x['fingertipMargin'] for x in proof['closed'])*1000,
        nonadjacent_glove_face_pairs_over_frames_before=sum(x['self'] for x in before.values()),
        nonadjacent_glove_face_pairs_over_frames_after=sum(x['self'] for x in after.values()),
        maximum_residual_glove_pairs_one_hand_frame=max(x['self'] for x in after.values()),
        new_glove_face_pairs=0,palms=by_side)
for lod in [1,2]:
    out[str(lod)]=summarize(lod)
    print('LOD',lod,{k:v for k,v in out[str(lod)].items() if k!='palms'})
held=json.loads((d/'held-final.log').read_text().splitlines()[-1])
assert held['handCount']==3008 and held['surfaceSamples']==384 and held['adjacentGlove']==0
assert '741 checks PASS' in (d/'held-final.log').read_text()
control=json.loads((d/'held-control.log').read_text().splitlines()[-1])
assert control['adjacentGlove']==8 and control['surfaceSamples']==384
assert '741 checks PASS' in (d/'held-control.log').read_text()
assert held['adjacentSkin']==held['tipPalm']==held['thumbPalm']==held['reinCrossings']==held['unchanged']==0
out['four_paces_control']=control
out['four_paces']=held
(d/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
