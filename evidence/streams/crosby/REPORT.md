# crosby stream — Crosby's Opera House auditorium matched to the 1866 engraving (T-4086)

Branch `claude/interiors-crosby-1798140000`, commit `b5f0986fff3107` on top of the base
`a8466d7d5dfa74`. Not pushed.

## 1. The redecoration date, settled first

Sources opened and read for this round (both fetched with curl on 2026-12-24):

- **Chicagology, "Crosby Opera House and Crosby Building"** (https://chicagology.com/prefire/prefire083/),
  which transcribes:
  - *Chicago Tribune*, 16 July 1871: the summer season is over and the building goes to the
    carpenters, painters, decorators and upholsterers for the fall (record
    `chicago_tribune_1871_09_29_crosbys_opera_house`, access note extended).
  - *Chicago Tribune*, 29 September 1871 (the press visit of 28 September): work since mid-July,
    still scaffolded; the new house differs from the old "in all except architectural lines"; stage
    dimensions unchanged. Same record.
  - George P. Upton, *Theodore Thomas* vol. I (1903), on the same page: first lit on Sunday evening
    8 October; the Monday 9 October reopening never happened (already in the record's note).
  - Sheahan, *Chicago Illustrated*, March 1866 (record `sheahan_1866_03_crosbys_opera_house`):
    gallery fronts "of open wire-work, painted in white and gold", cushioned with blue silk; the
    parquette rising from the orchestra nearly to the circle; six proscenium boxes.
- **House Divided, node 45796** (https://hd.housedivided.dickinson.edu/node/45796): the catalogue page
  for Leslie's 10 November 1866 cut (p. 116), with a "Download image" link to the 1199 x 1171 scan.
  I downloaded it into my scratch folder only and looked at it beside the renders (record
  `leslies_1866_11_10_crosbys_opera_house_interior`, access note extended).

**Ruling.** The scene (16:00, Sunday 8 October 1871) shows the house after the refit. The refit
kept the architecture, so the 1866 engraving still sets the shapes (circles, boxes, proscenium,
stage opening); the 29 September report sets the finishes. The two are kept apart below.

## 2. What changed, and the source for each

### Matched to the 1866 engraving (Leslie's; Sheahan for the fronts)
| Change | Source | Grade |
| --- | --- | --- |
| The balcony circle now ends 7 m from the middle of the house and the family circle 5 m. The upper one is shorter than the lower, as in the cut. The parquet circle still runs to the boxes. | Leslie's 1866 | where they end: reconstructed |
| Two tall round-headed panels with gilt mouldings and an oval cartouche on each side's bare wall between the circles' ends and the box stack | Leslie's 1866 | sizes and ornament: reconstructed |
| A pair of curtains looped back under a scalloped valance in each of the six box openings | Leslie's 1866 | cut and colour (crimson): reconstructed / inferred |
| Circle fronts as white and gold wire-work over a dim ground, in place of the black iron lattice | Sheahan 1866 | colour kept into 1871: inferred |

### Supported 1871 changes (Tribune, 29 September 1871)
| Change | Source | Grade |
| --- | --- | --- |
| Parquet chairs dyed crimson (the "crimson plush" of the 350 chairs) | Tribune | shade: reconstructed |
| Sofas in all three circles dyed scarlet (dress circle "scarlet plush", balcony "similar"; family circle crimson rep is drawn the same) | Tribune | inferred |
| A low black-walnut orchestra balustrade with white posts across the front of the parquet, with a gap on the centre aisle | Tribune | height, line, spacing and gap: reconstructed |
| The circle fronts get a crimson plush cushion; the 1866 blue silk is not reported again | Tribune (the seats' plush) | inferred |

Already there before this round and still right for 1871: the scarlet curtain with its flounce,
white and gilt boxes lined in crimson, walnut and maple parquet stripes, four-foot walnut dado,
black and crimson medallion carpets, and the gas ring in the dome.

LIBERTIES entry: **L-1871-crosbys-auditorium-match-4086** (`docs/LIBERTIES.md`).

## 3. Files touched (chicago/4d/)
- `tools/build_landmark_interiors_1871.mjs`: `crosbys()` has a per-level `ARM` end for the circles (`frontAt`/`tierAt`); the circles' void edges and arm seats follow it.
- `interiors/landmarks/crosbys_opera_house_1871.plan.json`: regenerated. No other landmark's plan changed.
- `interiors/lib/crosby-decor.mjs`: the panels, the box curtains, the wire-work fronts and the orchestra balustrade. Everything goes into the house's existing `lime_plaster`, `textile` and `grained_wood` batches, so no draws are added.
- `interiors/lib/models.mjs`: `modelFor` takes a kind's `theatre` entry for Crosby's `auditorium` and `theatre_tier` rooms in 1871. The model stays the same and only the cloth is re-dyed.
- `interiors/furniture/models.json`: `theatre` entries on `kinds.parlor_chair` (1860-1880) and `kinds.settee` (1865-1892). No `glb` or `lamp_bodies` entry was touched. The file was written with json.dumps(indent=1, ensure_ascii=False).
- `tools/test_interiors_models.mjs`: the re-tint test also walks `theatre` entries.
- `data/sources/` (the three records above): access notes and `what_it_supplies` only.
- `docs/INTERIORS.md` (Crosby section), `docs/LIBERTIES.md` (one entry), `changelog.d/crosby.json`.

## 4. Tests (from chicago/4d, all on the final code)
| test | pass / total |
| --- | --- |
| test_interiors_landmark | 21 / 21 (Crosby's peak of sampled views: 60 draws, 148,606 triangles) |
| test_interiors_models | 13 / 13 |
| test_interiors_generate | 5 / 5 |
| test_interiors_dress | 7 / 7 |
| test_interiors_furnish | 7 / 7 |
| test_interiors_windows | 6 / 6 |
| test_interiors_walk | 8 / 8 |
| test_interiors_ceilings | 7 / 7 |
`node tools/build_landmark_interiors_1871.mjs --check` clean; `node tools/changelog-entries.mjs --check` OK.
The first draft went over the phone's 150,000 triangles (150,126 on the stage). Thinning the
curtains, balusters and wire-work brought it back to 148,606, which leaves about 1,400 triangles
of headroom at Crosby's worst point.

## 5. Pictures (same poses before and after; desktop 1280x800, phone 390x780)
Pose = [x, z, target x, target z, floor, pitch] in plan metres.

| # | view | pose | desktop | phone |
| --- | --- | --- | --- | --- |
| 1 | `leslie`: the engraving's own camera, solved here (EXTRA_SHOTS) | [-4, -4, 9, 11, 0, 12] | b1 / a1 | pb1 / pa1 |
| 2 | `engraving` (the tool's named view, kept as it was) | [5.8, 1, -8, 11, 0, 16] | b2 / a2 | pb2 / pa2 |
| 3 | `box` | [10, 11, -3, 0, 5.6, -9] | b3 / a3 | pb3 / pa3 |
| 4 | `stage` | [0, 14, 0, -6, 1.1, 12] | b4 / a4 | pb4 / pa4 |
| 5 | `parquet` | [0, 0, 0, 13, 0, 13] | b5 / a5 | pb5 / pa5 |
| 6 | `balcony` | [0, -3, 0, 13, 5.6, -3] | b6 / a6 | pb6 / pa6 |
| 7 | `dress_side` | [-10.3, 2, 3, 5, 5.6, -32] | b7 / a7 | pb7 / pa7 |
| 8 | `gallery` (unchanged; for completeness) | [0, -11, 4, -27, 14.5, -4] | b8 / a8 | pb8 / pa8 |

`cmp-b.png` / `cmp-a.png` put the engraving beside view 1 before and after.

The tool's named `engraving` view looks from the west side toward the east boxes. That gives a
mirror image of the cut, with the stage on the left. View 1 stands on the east side of the parquet
and looks across at the west box stack, with the tiers on the left and the stage on the right, as in
the engraving. The tool file was not edited; the pose was given through EXTRA_SHOTS.

Leslie before picture 1: the published site had already been rebuilt by then. b1 and pb1 were shot
from a clone of the published site with the four changed files put back to the base commit. That
clone re-shot the named `engraving` view pixel-identical to the original b2, so its before is the
true before.

**Best pairs:** `cmp-b`/`cmp-a`; then 1 (leslie, desktop) for the shortened circles, panels and
the white and gold fronts; 5 (parquet) for the crimson chairs and the orchestra rail; 3 (box)
for the box curtains and the scarlet sofas; 4 (stage) for the fronts and sofas.

### Draws (from the tool's printed lines; logs `before*.log`, `after*.log` here)
| view | phone before | phone after | desktop before | desktop after |
| --- | --- | --- | --- | --- |
| leslie | 60 | 60 | 80 | 80 |
| engraving | 60 | 60 | 69 | 69 |
| box | 60 | 60 | 82 | 82 |
| stage | 60 | 60 | 78 | 78 |
| parquet | 60 | 60 | 69 | 69 |
| balcony | 60 | 60 | 62 | 62 |
| dress_side | 60 | 60 | 100 | 100 |
| gallery | 46 | 46 | 46 | 46 |
Every view reported `problems: []`. The phone sits at its 60-draw ceiling in the house both before and after.

## 6. Verdict against the engraving (view 1 against Leslie's)
**Matches now:** the arrangement. The circles wrap the house on the left. The upper circle stops
shorter than the lower, and tall round-headed panels with cartouches fill the wall between their
ends and the box stack. The stack of three boxes stands between columns, and the stage opens to
the right under a heavy swagged drapery, with the orchestra fenced in front of it. The circle
fronts are pale openwork with a cushioned rail.

**Does not match yet (still wrong):**
- **Circle plan.** The engraving's circles sweep in a smooth horseshoe, and their fronts bulge
  outward. Ours are straight runs joined at angles, with flat fronts. The engraving also shows
  slender iron columns with brackets under the first circle; we have none.
- **The box stack.** Leslie's shows a tall aedicule: two full-height clustered columns side by side
  with Corinthian capitals and leafy bases, three boxes stacked between them, and a Gothic-arched
  top with figures and cresting. Ours has a single fluted pilaster on each side and plain round
  heads. This is the biggest difference left.
- **The box curtains** are mostly hidden behind the pilasters from the parquet (they read in the
  box view, 3). The engraving's are lighter, lace-like and fuller.
- **Proscenium drapery.** The engraving shows fringed lambrequins and hanging banners with
  medallions over the opening. Ours are three plain swags.
- **Ceiling.** The engraving has a deep enriched cornice and a coved, frescoed ceiling running
  round the house. Ours shows flat white soffits under the circles and a plain cove.
- **Parquet circle.** Sheahan and Leslie's both show it rising steeply under the first circle, and
  the Tribune says the parquette floor was raised. Ours is level.
- **The orchestra rail** is straight; the engraving's is curved. The rail is decoration only, and
  the walker can pass through it.
- **Chairs.** The parquet chairs keep the kit's Meeks side-chair model, so their frames are wood
  where the Tribune reports gold leaf. On the phone they are the simpler stand-in chair.
- **Stage set.** The engraving shows a concert box set with an arched doorway and a garland
  frieze. Our sage arcade flat is kept: the Tribune reports only "new scenery painted", so the
  October 1871 scenery is unknown.
- **View 7 (dress_side)** still looks down over the circle's front from 1.3 m behind it, so the
  frame is half filled by the parapet's plain wood-grain back. A better pose or a dressed
  parapet back is left to do.
- **View 1 on the phone** stands near the parquet circle's front row, and a settee fills the
  bottom-left corner.

**Rights note for the lead.** `cmp-b.png` and `cmp-a.png` contain the Dickinson College scan. The
engraving itself (1866) is public domain. The House Divided page credits "Courtesy of Archives and
Special Collections, Dickinson College" and shows a Creative Commons logo, but no licence is named
in its text. Please check before uploading the comparisons; the scan is not committed anywhere.

## 7. Not done (time; the "if time remains" items)
- The gallery's glowing laylight and the light patch at the studio ceiling's inside corner
  (`crosby-rooms-decor.mjs`, view `gallery`) were not touched; a8 equals b8 within 7/255 per pixel
  (light-bake noise).
- No independent eight-axis critic score was run for these views.
- Untracked junk at the repo root: `publish.log` (from tools/publish.sh).
