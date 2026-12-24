# Civic stream: Court House and Chamber of Commerce (T-4090 follow-up), 2026-12-24

Branch `claude/interiors-civic-1798140000` in ~/Chicago4D/int-civic (not pushed). Head: `00c9394e2f556e`.
Commits after the base:
- `1131a29f456165` Civic interiors: a courtroom's bench, bar and jury box; the exchange's dais, boards and iron stairs
- `aaa4539a80f74d` Review: the president's dais raised and railed, the bench's panels prouder
- `00c9394e2f556e` Review: the Chamber's stairways iron in their strings and balusters too

## What changed and why

The aim was that a visitor can tell the courtroom from the exchange hall without a label. Before, the Circuit Court held a pine master desk, loose chairs and blocky pine pews, so it read as a generic hall under a dome. The exchange hall held tables, settees and a small desk.

**Circuit Court room (Court House, second story)**
- **Judge's bench on a raised dais at the north end.** The dais is 0.45 m high with a panelled front and a step. The bench has a high panelled front, a baize top and a panelled walnut back with a cornice. The judge's chair is raised onto it.
- **Clerk's enclosure** below the bench, with a panelled front and sides. The clerk's desk stands inside it.
- **Witness stand.** A low platform with rails on three sides and a raised chair.
- **Jury box** against the east wall, beside the north jury room's door. It has a panelled front and a return to the wall, and twelve chairs in two rows with the back row raised 0.25 m.
- **Bar.** A balustered walnut rail runs across the room with its gate open on the aisle. The spectators' benches stand behind it and counsel's tables in front.
- **Spectators' benches.** The pine `pew` became `walnut_pew`.
- **Judges' chamber moved behind the bench.** It swaps places with the County Superintendent, so the judge comes onto the bench by his own door. The Superintendent's room stays off the south side hall and keeps its door to the south jury room.

Source: Chicago Tribune, 24 February 1870 (`chicago_tribune_1870_02_24_court_house_wings`). It describes the Recorder's Court fitted in the same building, "besides the raised platform for the Judge, enclosure for the Clerk, jurors, attorneys, witnesses, etc., seats for eighty-four spectators". I read this on the chicagology.com transcription (prefire003) that the record already cites. The Circuit Court room itself is described in 1853 (`chicago_tribune_1853_01_25_court_house`) without furniture, so the room is fitted by analogy (inferred). Every form, size, position and the walnut are reconstructed.

**Exchange hall of the Board of Trade (Chamber of Commerce)**
- **President's dais at the middle of the north end.** It is 8 by 3.6 m and 0.75 m high, panelled, with two steps and a balustered rail. The president's desk and the officers' chairs are raised onto it. Source: Andreas vol. 2 p. 358 (`andreas_1885_v2_buildings`), "The president's desk, was in the center of a dais at the north end of the hall".
- **Two quotation blackboards** on the south wall under the gallery, either side of the archway. Each has a walnut frame, a painted head board, ruled columns, rows of chalked marks and a chalk ledge. The marks are not legible numbers. Source: Andreas vol. 2 p. 343 names "the bulletin board of the Board of Trade" (1862-63), and p. 358 describes the gallery "from which the secretary was wont to proclaim the markets". I read both in the Internet Archive OCR of the same scan the record cites. The board in the 1865 hall is inferred; its number, size, place and chalk are reconstructed.
- **Iron stairways.** Andreas p. 358 describes "two iron stairways, five feet wide, at the north end, and another seven feet wide at the south". The four flights now draw their risers, strings, newels and balusters dark iron and their treads paler worn iron, under the kit's wooden handrail. Before, they used the kit's grained wood.

The decor is drawn into the rooms' own batches in `grained_wood` and `lime_plaster`, with tints and no new meshes. The plan holds each fitting's floor with a low `stair_rail` blocker, as St. Michael's pulpit does, and raises the chairs that stand on the fittings (`blocks: false`).

## Files touched (chicago/4d/)
- `interiors/lib/civic-1871.mjs`: the court fittings' blockers and raised chairs, `walnut_pew`, the judges' chamber and Superintendent swap, the exchange dais blocker and raised desk, and the iron stair finish.
- `interiors/lib/civic-decor.mjs`: `courtFittings`, `exchangeDais`, `courtFurniture`, `presidentsDais`, `exchangeBoards`, and the `panels` and `rail` helpers (it imports `painter` from works-decor.mjs, as church-decor does).
- `interiors/lib/assemble.mjs` (shared, small): a plan flight may carry its own `finish`, and a finish may tint the `string` and `baluster`. Without those keys every other building's stairs draw as before.
- `interiors/landmarks/cook_county_court_house_1871.plan.json`, `chamber_of_commerce_1871.plan.json`: regenerated. No other landmark's plan changed.
- `data/sources/chicago_tribune_1870_02_24_court_house_wings.json`: the locator and supplies now include the Recorder's Court passage.
- `docs/LIBERTIES.md`: one entry. `docs/INTERIORS.md`: a paragraph in the T-4090 section. `changelog.d/civic.json`: checked with `changelog-entries.mjs --check`, OK.

**LIBERTIES entry:** `L-1871-civic-fittings-4090b`.

## Tests (from chicago/4d, on the final code)
| test | pass |
|---|---|
| test_interiors_landmark | 21/21 |
| test_interiors_models | 13/13 (no dropped pieces) |
| test_interiors_generate | 5/5 |
| test_interiors_dress | 7/7 |
| test_interiors_furnish | 7/7 |
| test_interiors_windows | 6/6 |
| test_interiors_walk | 8/8 |
| test_interiors_ceilings | 7/7 (memory_ceilings.json not touched) |

## Pictures (same poses before and after; desktop 1280x800 bN/aN, phone 390x780 pbN/paN)
Pose = [x, z, tx, tz, floor_m, pitch] in plan metres. Room-id views use the tool's own pose.

| # | view | pose | phone draws before -> after | desktop draws before -> after |
|---|---|---|---|---|
| 1 | Circuit Court from behind the spectators, north to the bench (`court_n`) | [-8.5,-10.1,-8.5,10,8.4,3] | 53 -> 51 | 53 -> 51 |
| 2 | Circuit Court from the bench end, south-east (`court_s`) | [-3.0,9.9,-12,-8,8.4,-3] | 51 -> 49 | 51 -> 49 |
| 3 | The court's dome, looking up (`dome`) | [-8.5,-8.5,-8.5,0,8.4,48] | 60 -> 60 | 67 -> 65 |
| 4 | Principal hall at the stairs (the "rotunda" stand; `hall`) | [0,-13.5,3,2,3,4] | 48 -> 48 | 48 -> 48 |
| 5 | Superior Court chancery chamber, third story (room view `chancery`) | tool's room view | 42 -> 42 | 42 -> 42 |
| 6 | Exchange hall from the floor, north to the dais (`exchange_n`) | [0,14.5,0,-24,9.1,5] | 60 -> 60 | 60 -> 61 |
| 7 | Exchange from the gallery, centre, the original T-4090 pose (`exchange_gal`) | [0,19.5,0,-20,15.1,-12] | 60 -> 60 | 60 -> 61 |
| 8 | Exchange from the gallery, off the stair well (`exchange_gal2`) | [9,18.4,-3,-20,15.1,-14] | 60 -> 60 | 62 -> 63 |
| 9 | Exchange from the floor, south to the gallery and boards (`exchange_s`) | [0,-12,0,20,9.1,3] | 60 -> 60 | 65 -> 66 |
| 10 | Mayor's office, main floor (room view `mayor`), the office | tool's room view | 47 -> 47 | 47 -> 47 |
| 11 | after only: the jury box from inside the bar (`jury`) | [-9.5,2.0,-14,8,8.4,-8] | - -> 43 | - -> 43 |
| 12 | after only: the Chamber's north-west iron stairway (`iron_stair`) | [-7,-17.2,-13,-24,2.6,12] | - -> 46 | - -> 46 |

Every phone view reported draws <= 60 and `problems: []`. The exchange's phone views read 60 both before and after, so the hall was already at the phone's cap. The raw printed lines are in before-*.log and after-*.log here. after-phone-chamber.log is the clean rerun: an earlier phone run overlapped a publish and was discarded.

Views 11 and 12 have no before pictures. I chose them after the before site had been republished. In the before pictures, the bench end shows in b1, b2 and pb1, and the old wooden flight shows through the archway in b9.

**Pairs that show the change best:** 1 (b1/a1, pb1/pa1): bench, bar and jury box from the public's side. 9 (b9/a9): the quotation boards under the gallery. 6 and 8 (a6, a8): the railed dais. 2 (a2): the witness stand and jury box. a11 shows the jury box and a12 the iron stair.

## What is still wrong (honest list)
- **The "rotunda".** The Tribune (1853) gives "a dome ceiling under the cupola in the centre of the building, having a sash in the centre 10 feet in diameter". The plan has no rotunda: the principal hall (view 4) is a flat-ceilinged corridor, and the old stand shows nothing new. The cupola dome over the hall's crossing is not built.
- **The exchange's sample tables and settees** are still the generic pine `long_table` and `settee`. The floor is otherwise bare, and from the south end the dais is small in a hall of 143 feet.
- **The boards.** Their chalk is abstract marks and the head boards carry no lettering. There are two boards; the real number and place are unknown. No telegraph desk or clock is drawn.
- **The stairs.** The iron is a flat dark tint on the plaster class, with no cast pattern or open risers. The landing rails round the wells (`landingRail`) and the handrails stay wood. The Court House stairs are unchanged; the 1870 Tribune gives iron-floored stairways for the wings only.
- **The court.** The judge's chair is the stock `office_chair`. The bench's back is a large plain walnut field from a distance. There are no inkstands, papers, Bible or law books. The dome view (3) and the chancery (5) are unchanged, and the chancery is still furnished as a generic public office, not as a courtroom.
- **Sources.** The p. 343 and p. 358 passages are cited in code, LIBERTIES and this report. I did not add them to the shared `andreas_1885_v2_buildings.json` locator, because other streams may edit that file.
- `publish.log` at the worktree root is untracked junk from the publish runs.
