# 1871 interiors, works stream (T-4093 follow-up), 2026-12-24

Branch `claude/interiors-works-1798140000` (worktree ~/Chicago4D/int-works). Not pushed.

## What changed and why

The group scored 3.24 of 10. The handover asked for iron joints, supports and thicknesses that look
built, timber at believable scale, plausible wear, a route that does not pass through equipment, and
believable domestic scale in the cottage and barn. I worked from the sources the modules already cite
(no new source records). Where a form is reconstructed, that is said in L-1871-works-equipment-4093b.

**Water Works engine room and gallery** (`interiors/lib/works-decor.mjs`, `works-1871.mjs`)
- **Defect: the flywheels went through the back wall.** The Pittsburgh engine's wheel stood about
  1.5 m into the back aisle, and Quintard's about 0.8 m (you could see it in the aisle_n view).
  `engineMeasures` now caps the beam's half-length so the wheel (radius 1.7 m at Quintard's scale)
  stays 0.5 m inside the room's back wall. Reconstructed: Andreas gives no engine dimensions.
- **Defect: visitors walked through the engines.** Engines, leg boots, posts, measures and garners
  were decor only, so nothing in the walk knew about them. Each one now sits on a seated flat
  patch that blocks walking, using existing kinds: `grease_stain` (the engineer's boarded floor
  round each bed, black with oil), `floor_wear` and `stand_wear` (boards worn and dusty round the
  elevator machinery). These are both the wear and the obstacle. The rooms are still reachable:
  every room keeps walkable cells, checked with walk.mjs `reach` on the held bake.
- **Iron joints added** (reconstructed, after the beam-engine type): nuts along the bedplate's
  flange, a bolted base plate and neck ring on each column, cylinder flanges with bolt circles, a
  smaller valve chest on the cylinder, plummer blocks with cap bolts, a centre boss and end pins on
  the beam, stuffing boxes on bolted covers for the pump rods, a crosshead, a strap end on the
  connecting rod, and bolted feet on the pedestal bearings.
- **Colour:** the iron is darker (green 18,27,21), because 38,52,42 still read mint in the gallery's
  daylight. The steel is a dull oiled grey (64,66,72); at 236 it read white.
- **Gallery edge:** the floor now carries out 0.3 m past the arcade wall on a nosing whose face shows
  the floor's depth, and that nosing sits on cast-iron consoles bolted to the wall. These replace
  the 0.6 m stubs that hung under the fascia. The railing stands on the nosing, and each standard
  has a bolted shoe.

**Galena elevator** (Trollope 1862 for the measure and the divided trunk)
- **The measure is now at the attested size.** Trollope's measure holds forty bushels (1.41 m3).
  The old box was 1.8 x 1.8 x 1.4 m, about 4.5 m3. It is now a box 1.25 m square and 0.72 m deep
  on a 0.5 m hopper bottom, about 41 bushels (inferred from the attested capacity).
- **The scale is a framed structure** (reconstructed): sills, ten-inch posts, girts, knee braces,
  iron straps with bolts at the post feet and heads, two bearers carrying the measure on
  knife-edge irons, and the measure banded in iron. The beam stands on a bolted iron pillar with a
  counterpoise hanger and a link to the levers. The porter's place at the beam is left walkable.
- **Working floor:** the posts and leg trunks now show their grain running up the timber (it ran
  across them). Each post has an iron shoe, and its bolster has straps and bolts. The trunks have
  corner irons, and each boot has a bolted door. The posts are 13 in square at a 12 ft bay, unchanged.

**O'Leary barn and cottage** (Andreas vol. 2, pp. 707-708, for what the barn held)
- **The stalls faced the wrong way.** `facing_deg` is the direction a piece's front looks, and its
  depth runs along that direction. The four cow stalls faced north and overlapped each other by
  0.5 m. They now face the aisle: 1.1 x 1.5 m each, 1.14 m apart. The horse's stall faced the north
  door; it now faces the aisle at 1.4 x 1.9 m. The aisle between is about 0.8 m. The barn is 14 x
  18 ft inside.
- **The aisle and north door were blocked.** The "litter" was a blocking straw mound 1.3 x 2.4 m in
  the middle of the aisle. It is now `straw_litter` lying flat underfoot. The loft ladder stood in
  the north doorway; ladder and hatch are now in the north-east corner, with hay dropped at the
  ladder's foot. The hay moved to the north-west corner, clear of the door. The fork and harness
  pegs had been stretched along the floor (their footprint scaled a 0.1 m deep model to 1.4 m).
  They now hang on the east wall.
- **Cottage:** the McLaughlins' bed faced west and stood 0.23 m into the side wall, with its
  headboard across the room. Its head is now against the back wall, and it is 1.32 x 1.9 m.

## Files touched
- chicago/4d/interiors/lib/works-decor.mjs, chicago/4d/interiors/lib/works-1871.mjs
- chicago/4d/interiors/landmarks/{chicago_pumping_station,galena_elevator,oleary_cottage,oleary_barn}_1871.plan.json
  (regenerated; no other landmark's plan changed)
- chicago/4d/docs/LIBERTIES.md (one entry: **L-1871-works-equipment-4093b**), chicago/4d/docs/INTERIORS.md (works section)
- chicago/4d/changelog.d/works.json

## Tests (from chicago/4d, run after the last commit)
test_interiors_landmark 21/21, test_interiors_models 13/13, test_interiors_generate 5/5, test_interiors_dress 7/7,
test_interiors_furnish 7/7, test_interiors_windows 6/6, test_interiors_walk 8/8, test_interiors_ceilings 7/7.
The landmark test's peaks: Water Works 60 draws and 55,544 triangles; Galena 39 draws and 27,306;
cottages 52 draws and 5,916; barn 24 draws and 1,470. tools/memory_ceilings.json was not touched.
models.json was not touched: a new brick wear model would have needed the architecture contact sheet
regenerated, so the engine floors use the existing `grease_stain` kind instead.

## Pictures (same pose before and after; x, z, tx, tz, floor, pitch in plan metres)
| # | view | pose | landmark |
|---|---|---|---|
| 1 | engine_floor: the Pittsburgh engine from the central aisle | [0.5, -7.4, -6.4, -1.5, 0, 8] | chicago_pumping_station_1871 |
| 2 | gallery_look: from the front gallery down to the engines and across to the far gallery's edge | [-14, -13.2, -6.4, -3, 5.487, -18] | chicago_pumping_station_1871 |
| 3 | aisle_n (room view): the back aisle, where the flywheel came through the arcade | the tool's room-id view | chicago_pumping_station_1871 |
| 4 | scale_view: a measure on the scale floor, with the teller's desk | [-3.2, -1.2, 0.62, -7.2, 21, -8] | galena_elevator_1871 |
| 5 | leg_view: a leg's boot and trunk on the working floor, by its car door | [4.6, -4.4, 0.62, -9.6, 0, 2] | galena_elevator_1871 |
| 6 | cottage_main: the McLaughlins' front room | [2.2, -4.8, 0.2, -1.6, 0.6, -10] | oleary_cottage_1871 |
| 7 | cottage_bed: the bedroom through its door | [0.4, -2.2, -2.3, -2.7, 0.6, -15] | oleary_cottage_1871 |
| 8 | barn_view: the stable from inside the south door | [1.1, -2.3, -0.6, 1.8, 0, -12] | oleary_barn_1871 |

Desktop 1280x800: b1..b8 / a1..a8. Phone 390x780: pb1..pb8 / pa1..pa8. a1-a3 and pa1-pa3 are after
the review round. The shooter's printed lines are in logs/.

**Show the change best:** 4 (the measure at forty bushels in a braced, strapped frame), 1 and 2
(bolted iron, the darker paint, the wheel inside the room, consoles under the gallery edge),
5 (posts with upright grain and iron shoes), 8 (stalls facing the aisle, the litter flat).
Pair 6 barely changes: the front room's furniture comes from the kitchen kit, not this stream.

## Phone draws (limit 60; every view problems: [])
| view | before | after |
|---|---|---|
| 1 engine_floor | 60 | 60 |
| 2 gallery_look | 60 | 60 |
| 3 aisle_n | 60 | 60 |
| 4 scale_view | 31 | 31 |
| 5 leg_view | 39 | 39 |
| 6 cottage_main | 41 | 41 |
| 7 cottage_bed | 41 | 41 |
| 8 barn_view | 25 | 24 |
(Desktop: Water Works 72/66/77 before, 73/67/78 after; within 160.)

## Liberty
L-1871-works-equipment-4093b (docs/LIBERTIES.md, appended).

## Still wrong (honest list)
- The Water Works walls and ceilings are flat white plaster. Under daylight the room reads stark,
  and the cast-iron texture still shows pale blotches. The paint tint can only darken it so far
  without changes to surfaces.mjs or lit.mjs, which this stream may not edit.
- The engines are still one reconstructed beam-engine type at three scales. No drawing of the
  Quintard or Pittsburgh engines was found. They have no parallel motion and no air pump or
  condenser, and they are not drawn after either engine.
- The grease-stain boards round each engine show only as a thin strip beside the stone plinth. At
  tint 0.5 they read as ordinary pine, not oil-black.
- The gallery still has the generic hall chair (an X-frame chair) from the kind's furnishing.
  The side galleries were not given their own view.
- The elevator: the stair to the garner floor draws a white plastered soffit, which comes from
  the shared stair code. The working floor's river side is overexposed white. Dust and wear
  patches on the pine floors are barely visible (tints 0.8 and 0.82). The garner floor's belts
  still hang at head height between the blocked patches.
- The barn's aisle is narrow (about 0.8 m, with 0.4 m walkable after the walker's clearance). The
  stall model is one generic pine box with no manger or hay rack per stall, and the kerosene
  "lantern" draws as a glass globe on a bracket. There are no animals, by rule.
- The cottage front room's stovepipe stops partway up the wall, and its furniture comes from the
  generic kitchen kit. Both are outside this stream's modules.
- The independent critic has not re-scored these rooms. No new score is claimed.

## Untracked junk
~/Chicago4D/int-works/publish.log (publish output, at the repo root; not committed).
