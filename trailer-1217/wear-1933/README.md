# 1933 visitors in 1933 clothes (2026-12-18)

Kevin, 2026-12-18: "ok the people walking around in 1933 are not in 1933 period clothing, can you fix that?"

The 1933 crowd walks on the 1904 bodies (frock coats, derbies, floor-length skirts, plumed picture hats). The chicago branch `claude/1933-clothing-1797555232` dresses them for 1933 at load:

- **Skirts** are cut at mid-calf in the cloth, and girls' frocks at the knee.
- **Frock coats** are cut to lounge-suit length.
- **Men** get light summer suitings, a felt, boater or Panama, and their own shirt and tie.
- **Women** get their own dress colour or small print and a small hat; the 1904 plumes are put away.

**Rig:** Mac GPU, headed Chrome, 1920×1080, `--detail full`, Ultra on, year 1933, 1 Jul 12:30.

**How the stills were taken:** `shoot33.sh` and `close.py`. The crowd is stepped a fixed 240 frames from 12:30, then held (`setAnimationHold`, `setHeldStreets`). Each camera stands 4.5 m from a visitor, facing them.

**Before** is dev's code; **after** is the branch. Both use the same procedure, so the people stand in the same places (`poses.json`; the two runs agree within 5 cm).

| File | What |
|---|---|
| `pairs-sheet.jpg` | Four before/after pairs (frames 5, 2, 3, 1) |
| `pair-N.jpg` | Each frame, before on the left |
| `before-N.jpg`, `after-N.jpg` | The full-size stills |
| `study-pairs-sheet.jpg`, `study-pair-N.jpg`, `study-N.jpg` | **Final.** Second pass, same cameras (`study-poses.json`). Kevin's follow-up was: "There was a whole clothing study and application for the people before you replaced the people". In this pass every fair person wears that study (`fair-wardrobe-1933.js` `studyLook`, after the Midway photograph): its colours and prints, a cloche, straw, felt, boater or cloth cap or a bare head, and a jacket or shirtsleeves (shirtsleeves on the working man's body). |
| `closeup-after.jpg` | Two near (full-detail) figures, after: a grey lounge suit and boater, a gingham dress to the calf with a straw hat. This was taken on an earlier build of the branch, before the coat and plume fixes for middle-distance figures; near figures are dressed the same way in the final build. |

**What still shows its 1904 origin:**

- **Bodices** keep the 1904 cut: the shirtwaist's full sleeves and the jacket's basque.
- **Middle-distance hats.** The crowd's middle-distance bodies draw a woman's hat in her new hat's colour, but on the 1904 hat's shape (now without plumes).
- **New bodies needed.** Proper 1933 dresses, suits and hats would need new bodies modelled from dated photographs. This is recorded in LIBERTIES.md as L-1933-fair-people-dress.
