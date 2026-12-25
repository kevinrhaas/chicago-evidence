import json, pathlib
R=pathlib.Path('/home/user/chicago/chicago/4d/data/humans/variation/portraits')
TAIL=" Read by eye from the same portrait (T-4295), on axes its marks cannot measure from one view; each value replaces the body's own lean as the prior on that axis, and the marks still move it where they can. Visual reconstruction, not measured dimensions."
E={
 'pa1904_buckingham_e':({'cheek_volume':-0.15,'nose_hump':0.25,'nose_length':0.15},
   "A lean, long face in his seventies: the cheeks spare above the beard, a long nose with a high bridge."),
 'pa1904_clark_john_m':({'cheek_volume':0.4,'cheek_inner':0.2,'jowls':0.4,'jaw':0.3,'chin_width':0.2,'nose_width':0.15,'double_chin':0.3},
   "A broad, heavy face: full cheeks, heavy jowls over a wide jaw, a broad chin and a fold of flesh under it resting on the collar, a nose broad at its wings."),
 'pa1904_field_marshall':({'jaw':0.25,'chin_width':0.2,'cheekbones':0.1,'brow_ridge':0.15},
   "A firm, square lower face: a broad angular jaw and a wide chin, the cheeks not full, the eyes set under a marked brow."),
 'pa1904_gorton_frank_s':({'cheek_volume':0.35,'cheek_inner':0.15,'jowls':0.25,'jaw':0.3,'chin_width':0.15},
   "A broad, fleshy face: full cheeks, a heavy wide jaw with the start of jowls, a broad chin."),
 'pa1904_keith_elbridge_g':({'cheek_volume':-0.2,'cheekbones':0.2,'brow_ridge':0.15},
   "A lean, long face: spare cheeks hollowed under marked cheekbones, the eyes deep under the brow."),
 'pa1904_kimball_william_w':({'cheek_volume':0.15,'jowls':0.25,'nose_hump':0.2,'brow_ridge':0.2},
   "Seen in three-quarter profile: a high-bridged nose, a heavy brow, and a full lower face with a jowl along the jaw."),
 'pa1904_lowden_frank_orren':({'cheek_volume':0.3,'cheek_inner':0.15,'jowls':0.1,'jaw':0.1},
   "A full, smooth, rounded face at forty: full cheeks and a soft, rounded jaw line."),
 'pa1904_pike_eugene_s':({'cheek_volume':0.3,'cheek_inner':0.15,'jowls':0.3,'jaw':0.15},
   "A full, round face: full cheeks and soft jowls along a rounded jaw."),
 'pa1904_shipman_daniel_b':({'cheek_volume':0.15,'jowls':0.3,'jaw':0.3,'chin_width':0.2,'brow_ridge':0.15},
   "A strong, broad face: a heavy square jaw with jowls beside deep folds from nose to mouth, a wide chin, a marked brow."),
 'pa1904_shortall_john_g':({'cheek_volume':0.25,'jowls':0.25},
   "A full face: full cheeks and a soft jowl along the jaw."),
 'pa1904_walker_henry_h':({'cheek_volume':0.4,'cheek_inner':0.2,'jowls':0.25,'jaw':0.2,'double_chin':0.25},
   "A round, full face: full cheeks, a soft heavy jaw and a fold of flesh under the chin."),
 'pa1904_young_lawrence_a':({'cheek_volume':-0.1,'cheekbones':0.1,'jaw':0.15},
   "A young, lean, angular face: spare cheeks and a defined jaw."),
 'glessner_williamson_martha_l':({'cheek_volume':0.35,'cheek_inner':0.15,'jaw':0.1,'jowls':0.05,'chin_width':0.1,'cheekbones':0.0},
   "A broad, round, full face: full cheeks with no hollow under the cheekbones and a broad soft jaw and chin, not the women's body's narrow young jaw."),
}
for p,(vals,why) in E.items():
    path=R/f'{p}.json'; txt=path.read_text(); d=json.loads(txt)
    assert not (d.get('read_by_eye') or {}).get('values'), p
    for k in vals:
        if k not in d['axes']:
            assert k=='double_chin', (p,k); d['axes'].append(k)
    d['read_by_eye']={'ticket':'T-4295','values':vals,'basis':why+TAIL}
    path.write_text(json.dumps(d,indent=1,ensure_ascii=False)+('\n' if txt.endswith('\n') else ''))
    print(p, vals)
open('/tmp/h09c/people.txt','w').write('\n'.join(E)+'\n')
