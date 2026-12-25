# T-4294 (People H08): close-up head and outfit together

Candidate switch: add `?closeup=h08` to the address. Without it nothing changes.
It applies to John J. Glessner (glessner_john_j_1904) and Mary Reynolds
(reynolds_mary_1904_maid) at detail levels 0 and 1 only.

What the candidate changes (renderers/web/js/human-closeup.js):
- a lash line and a soft socket shade baked per vertex from the lid edges;
- hair roots: skin near the face's own hair cards (a moustache) is speckled toward the hair colour;
  skin beside the cap is left alone (rounds 3 and 4);
- the hair cap is tinted to the strand cards' colour (Mary's lighter cap read as dark bars over red);
- the hairline thins into strand ends and fades over hair-coloured scalp instead of a hard cut; it never
  recedes (second round, after the owner's "a little bald" behind Mary's ear: the first cut the cap back);
- standing collars are eased onto the neck (neck no longer pokes through John's collar;
  Mary's white collar sits on the neck, layered over the bodice).

Rig: `node tools/closeup_pair_h08.mjs <out-dir>` (stage tools/people_match_stage.html,
headless Chromium with SwiftShader, so software lighting, no hardware GPU).
- `rig/<person>/`: stills at the town lens (72 degrees) at 1.5 m and 3 m, sun and shade,
  desktop 1280x800 and phone 390x780, with head crops; detail lens (20 degrees) front,
  quarter and profile; turntable 8 bearings; talking 6 frames.
- `rig/pairs/`: before (top) / after (bottom) sheets. The PNGs at this folder's top are
  copies of the main sheets with short names (md, ms, jd, js, mt, jt, mk, jk, mp, jp, mw, jw).
- `blind/01.jpg` .. `blind/10.jpg`: ten A/B pairs in random order (seed 4294).
  Pick the better of A and B for each before opening `answer/key.json`.

Not done here: the 8/10 blind preference is the owner's review; no Blender pass
(no Blender in the cloud container); moustache and shoulder edges unchanged;
no hardware-GPU evidence.

## Blind review, round 1 (owner, 2026-12-24)

Pairs from the second-round build (key: `answer/round1/key.json`). Picked: 3 B, 4 A, 5 B, 6 A, 8 B, 10 A;
pairs 1, 2, 7, 9 not picked. Candidate preferred in 4 (3, 6, 8, 10), today in 2 (4: John at 3 m in
shade; 5: John's turntable). Below the 8 of 10 the ticket asks. Note on 6, 8 and 10: "the hair casts a
shadow" (the scalp tint's fall onto the brow and temple).

Third round answers that note: the scalp tint stops inside the cap's outline, the root band falls off
fast, and a fringe's undercoat under a hat no longer makes roots of the ears and cheeks (John's grey
cheek in side views). Owner on the third round: "This shadow still shows here" (a faint speckled band on the skin beside
Mary's hairline). Fourth round: no tint is laid on skin beside the hair at all (root speckle only at
the face's own cards; the scalp tint is gone); the outline still only thins and the cap keeps the
cards' colour. `hl.png` is her hairline close up (9 degree lens). `blind/` and `answer/key.json` are
the fresh pairs from this build (seed 23).
