# Bank stream: First National Bank vault and offices, Field, Leiter & Co. goods (T-4091)

Branch `claude/interiors-bank-1798140000`, head `ae190469c5f87e` (one commit on the base `a8466d7d5dfa74`). Not pushed.

## Pictures

Same poses before and after. Desktop 1280x800 is `bN.png` and `aN.png`. Phone 390x780 is `pbN.png` and `paN.png`. The poses are in `poses.json`, given as [x, z, tx, tz, floor_m, pitch] in plan metres.

| N | View | Landmark | Pose |
| --- | --- | --- | --- |
| 1 | the vault from its doorway, toward the great safe | first_national_bank_1871 | [0, 6.3, -0.1, 11.6, 2.6, -8] |
| 2 | the president's room from its door | first_national_bank_1871 | [-4.05, 8.15, -4.6, 10.8, 2.6, -16] |
| 3 | the cashier's room from its door | first_national_bank_1871 | [4.15, 8.15, 4.6, 10.7, 2.6, -16] |
| 4 | the banking room from the public's side, toward the counter | first_national_bank_1871 | [0.5, -9.5, 0, 6, 2.6, -4] |
| 5 | first-floor salesroom, the north aisle toward the back | field_leiter_1871 | [5.2, -18.5, 5.2, 6, 0, -6] |
| 6 | first-floor salesroom, the north wall's shelving and counters | field_leiter_1871 | [7.6, -12, 12.4, -7, 0, -8] |
| 7 | second-floor salesroom down the tables | field_leiter_1871 | [-6.9, -19, -6.9, 10, 4.95, -10] |

The pairs that show the change best:
- **1 and p1 (vault).** Before, the desktop showed a small safe and the phone a pale stretched block. Now there is a great safe with two doors, four hinges, a dial, a keyhole and handles, in an iron-lined vault.
- **2 and 3 (offices).** Account books now lie open, ruled in red and blue, beside a closed ledger and an inkstand.
- **6 (store shelving).** The cloth now reads as bolts and folded goods. Before, it read as hollow chevrons.
- **5 and 7.** The iron columns now read as iron, set against the walnut and the cloth.
- **4.** The counter's iron front is now dark bronze. Before, it was pale blue-grey.

## Phone draws (problems: [] in every view; the limit is 60)

| View | Before | After |
| --- | ---: | ---: |
| 1 vault | 45 | 46 |
| 2 president | 45 | 46 |
| 3 cashier | 45 | 46 |
| 4 banking | 45 | 46 |
| 5 store aisle | 49 | 48 |
| 6 store wall | 49 | 48 |
| 7 upper floor | 50 | 49 |

Desktop draws are the same numbers (see `before-draws.txt` and `after-draws.txt`).

Triangle peaks from `test_interiors_landmark`: First National Bank 23,036. Field, Leiter & Co. 103,048 against the 150,000 limit; the cloth drawn into the shell adds about 37,000.

## What changed and why

The ticket asked us to recheck what stands there now. The current furniture was checked in the BEFORE pictures:
- The 1871 safe is a generated model, drawn at its own size. On the desktop it is about 0.96 by 1.3 m. On the phone the procedural safe is stretched to its 1.6 by 1.9 m seat, so it is a pale block with no door. This is the critic's "safe with no door".
- The goods are `cloth_bolts`: six-sided tubes with no end caps. They read as chevrons.
- On the second floor, the goods were spread across the tables' short axis, so they sat off the tables' edges.
- The office desks were bare.

### Bank (`interiors/lib/commerce-1871.mjs`, `interiors/lib/commerce-decor.mjs`)
- **The great safe.** It is drawn in the vault's plaster batch: a japanned body near black on a plinth, under a cornice with a gilt band. It has two doors 4 cm proud of the front, each hung on two great hinges (a knuckle and a strap), with a gilt panel line and a steel lever handle. Over the seam are a brass combination dial with its knob and a keyhole escutcheon. A maker's plate sits above the doors.
  - Size: 1.5 m wide, 2.1 m high, 1.15 m deep.
  - The Tribune of 18 August 1868 (`chicago_tribune_1868_08_18_first_national_bank`) gives the cash vault as six by nine feet, holding a safe of twelve tons. The size is inferred from that weight. The form and finish are reconstructed.
  - The safe's seat is now a walk blocker (`stair_rail`, 0.02 m high), as the store's column bases are.
- **The vault.**
  - It is lined with iron plates to the ceiling, with seams standing proud (reconstructed).
  - The vault's own iron door stands open, square to the banking room's wall by the doorway. It shows its bolts, hinges, wheel and bolt-work plate (reconstructed), and a blocker seat keeps the walker off it.
  - The strongbox was moved aside so the safe can be seen.
  - A new dressing family, `vault`, replaces the coat, broom and sacking of the `store` family with ledgers, shelf goods and a scuff.
- **Account books.** Open ledgers lie on the president's, the cashier's and two of the bookkeepers' desks. Each has cream pages ruled in blue with red money columns and lines of entries in ink, a calf binding, and a closed ledger with a gilt band and an inkstand with pen beside it. The third bookkeeper's desk has the open book only. All of this is reconstructed.
- **The cashier's room.** It gains a clerk's standing desk, a stool and a ledger. These reuse models already in the building, so there are no new draws.
- **The offices' dressing.** A new `bank_office` family is the office family without the coat on a peg. That coat rendered as a blue cone on the president's wall. Rag rug, curtains and wood basket are also dropped.
- **The counter.** The banking room's plaster carries the marble floor's pattern, and a tint on it reads pale and blue-grey; the round-one "blue counter" is still visible in b4. The iron front and screen now use the fine-wood class (`grained_wood`), which takes the bronze as a dark iron (a4).

### Store (`commerce-1871.mjs`, `commerce-decor.mjs`, `interiors/furniture/models.json`, `interiors/furniture/dressing-kit.json`)
- **Goods as cloth.** The goods are now drawn as cloth into each floor's existing `textile` batch, listed in the plan's `goods[]`, which adds no new class or draw. The `goods` seats are gone. Four kinds of cloth are drawn:
  - **flat bolts** stacked with their folded edges toward the aisle
  - **folded piles**, stepped at their edges
  - **muslins on six-sided rolls**, capped at the aisle end
  - a **length unrolled** from a bolt across a counter or table and over its front edge
- **Where the goods stand.** They are fitted to the shelf heights the `shelving` model draws, and laid along the tables' long axis.
  - Departments follow the Tribune of 13 October 1868 (`chicago_tribune_1868_10_13_field_leiter`): on the first floor, silks and dress goods on the north wall, shawls among them, and linens, gloves and hosiery folded in the low shelving; on the second floor, staple cottons, dress goods, silks and muslins.
  - Which goods stand where, and all the colours, are reconstructed.
- **Walnut.** The walnut counters and shelving are darker. The kit allows a re-tint only, not a change of class, so they stay `pine_boards`.
- **Second-floor tables.** A new authored kind, `walnut_table`, replaces the pale `long_table`. It is listed in `authored_kinds`.
- **Removed kinds.** `dress_goods_navy`, `_claret`, `_brown` and `_grey` are no longer seated, so they are removed from `kinds` and `authored_kinds`.
- **Columns.** The iron columns are painted dark bronze green, with gilt bands and alternate gilt facets on the capital. Before, they read as white marble. The colour is reconstructed.
- **Dressing.** `sales_floor` now takes `drygoods_store`, which is the drygoods family without the hollow `cloth_bolts`. `sales_floor` is used only by this plan.

### Docs
- `docs/INTERIORS.md`, under the T-4091 section: a paragraph on this review.
- `docs/LIBERTIES.md`: one new entry, **L-1871-bank-vault-store-goods-4091**.
- `changelog.d/bank.json` passes `node tools/changelog-entries.mjs --check`.

## Files touched
- chicago/4d/interiors/lib/commerce-1871.mjs
- chicago/4d/interiors/lib/commerce-decor.mjs
- chicago/4d/interiors/furniture/models.json (kinds and authored_kinds only)
- chicago/4d/interiors/furniture/dressing-kit.json (families `vault`, `bank_office`, `drygoods_store`; mappings for bank_vault, bank_office, sales_floor)
- chicago/4d/interiors/landmarks/first_national_bank_1871.plan.json and field_leiter_1871.plan.json, regenerated. No other landmark's plan changed. Field, Leiter's plan grew to 343 KB with `goods[]`.
- chicago/4d/docs/INTERIORS.md, chicago/4d/docs/LIBERTIES.md
- chicago/4d/changelog.d/bank.json

## Tests (from chicago/4d, final state)

| Test | Pass | Fail |
| --- | ---: | ---: |
| test_interiors_landmark | 21 | 0 |
| test_interiors_models | 13 | 0 |
| test_interiors_generate | 5 | 0 |
| test_interiors_dress | 7 | 0 |
| test_interiors_furnish | 7 | 0 |
| test_interiors_windows | 6 | 0 |
| test_interiors_walk | 8 | 0 |
| test_interiors_ceilings | 7 | 0 |

The first models run failed twice, and both are fixed. A kind may not move a part to another class: I had tried walnut on `grained_wood`. And the four goods kinds were left unseated.

## Still wrong (honest list)
- **The vault's open door** (left edge of a1 and pa1) still reads blue-grey, with a pale bolt-work plate and a cream wheel. This happens even in the vault's batch, so the cause is its light, not the pattern. It needs a much darker tint, around [14, 18, 16], and a darker plate. I found this in the one review round and did not do another.
- **The flat bolts read a little like stacked books** at a distance. Rounded folded edges or board ends would help.
- **The vault's shelving is plain pine**, and its ledgers are dark slots. The vault's walls are iron while its shelves are pine.
- **The store's counters keep the pine grain and knots** under the walnut tint, because the class cannot change. A walnut-coloured class or texture would need a kit decision.
- **The banking room's ceiling and walls are still bare.** The gas pendants and the round-one points on ceilings are untouched.
- **The officers' rooms' walls** carry only the existing print, map and notices.
- **Not done in this stream:** the regrade of all 18 views on eight axes, and the T-4529 record. I took 7 views, not 18. The cloak room, elevator engines, stair hall and the second-floor offices were not shot. The wholesale, heads' and private offices did not get desk books.
- `publish.log` at the worktree root is untracked junk from the publish runs.
