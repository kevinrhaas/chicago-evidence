# Chicago, 1871 · Garrets and shop stairways

[PR #3575](https://github.com/kevinrhaas/chicago/pull/3575) · [Walk tests](https://github.com/kevinrhaas/chicago/blob/2ca8a4a39095bd080523e212d1da33a35a550785/chicago/4d/tools/test_interiors_walk.mjs) · [T-4950](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4750-4999/T-4950-shop-planner-keep-garret-doors-reachable-past-st.md)

## Where the doorway meets the stair

[![Reachable floor and stair direction in seven 1871 garrets](diagrams/garret-access.png)](diagrams/garret-access.svg)

The diagram shows the top floor in each plan before and after the change. With the same stair footprints, reachable floor in these garrets rose from 57.25 to 102.04 m² on the unfurnished 5 cm grid, excluding the stair footprints. All 14 garret rooms have a way in. Six wells still isolate some floor on the opposite side. Three of the rooms with stairs trade a little reachable area for a route to the next room.

A hall chair in the hip-roofed house could block the way from its front door. A separate check from each entrance exposed the break. The revised furnishing check removes the chair and preserves the connection between street and yard.

## Checks across the building kits

- The [24-per-kit comparison](sample/compare24-final-method.md) covered 408 plans across 17 kits. Eight buildings had a total of 38 inaccessible rooms and five inaccessible stair flights before the change. The revised plans passed all 408, including the 75 with split garrets. [Individual results](sample/compare24-final.jsonl)
- The [commercial comparison](commercial/totals.json) generated 1,029 four-, five- and six-storey kit plans twice and walked the 18 that changed. Sixteen gained routes to 144 rooms and 25 flights. All 391 rooms and 63 flights in those 18 are now reachable. Two plans already had full access. The samples overlap and their gains cannot be added together.
- Eight of those 18 plans have changes to internal openings. The new stair positions leave twelve fewer direct doors from halls into side rooms. These rooms still connect through adjoining rooms. The check found no loss of exterior openings. [Opening comparison](commercial/portals.json)
- The five- and six-storey examples keep all 61 rooms, riser counts and 122 exterior openings. The first stair uses a 24 cm tread in place of 26 cm. The six-storey shop has two fewer direct internal doors. [Detailed comparison](sample/compare-shop-portals.jsonl)

## Reproduce the comparisons

Run from a shell with Node, using the absolute paths of the two `chicago/4d` directories. The comparison uses [the earlier planner](https://github.com/kevinrhaas/chicago/tree/bfa7810602eff0c188a888499fb9cd9b300900e3/chicago/4d/interiors/lib) and [the revised planner](https://github.com/kevinrhaas/chicago/tree/2ca8a4a39095bd080523e212d1da33a35a550785/chicago/4d/interiors/lib). For the commercial comparison, the report recorded the Git revision before the second commit while the final source was on disk. Use the source hashes in the report to identify the tested code.

```sh
node diagrams/garret-access.mjs "$BEFORE" "$AFTER" garret-access.svg
node sample/compare24.mjs --all "$BEFORE" "$AFTER" > sample-results.jsonl
node sample/compare-shop-portals.mjs "$BEFORE" "$AFTER" > openings.jsonl
node commercial/compare.mjs "$BEFORE" "$AFTER" output
node commercial/portals.mjs "$BEFORE" "$AFTER" output
```

## Start at each entrance

The [furnished walk](routes/) starts at the 22 thresholds of nine buildings. The simulation uses the viewer’s walker at 60 updates per second. The seven garret cases above and the two tall shops have a total of 125 rooms and 19 flights. We repeated the walk to each room and back from each individual entrance. All 372 round trips passed per layout, or 744 across both layouts. The entrance runs include each flight in both directions and verify the exterior doors when open and when closed. These runs do not include the street approach, crowd, rendering or manual control.

Run the following in the revised checkout’s `chicago/4d` directory. Set `ROUTES` to the absolute path of the [route folder](routes/).

```sh
node "$ROUTES/garret-walk.mjs" > plain.json
node "$ROUTES/garret-walk.mjs" --drawn > drawn.json
node "$ROUTES/garret-walk.mjs" --every-door=plain.json > plain-doors.json
node "$ROUTES/garret-walk.mjs" --drawn --every-door=drawn.json > drawn-doors.json
node --test --test-concurrency=1 tools/test_interiors_walk.mjs tools/test_interiors_generate.mjs
```

The [14 local walk and shop tests](checks/walk-and-shops.log) passed, including the 710 buildings whose template form the sheets select. A separate survey of the full generated dataset is underway. Some narrow garrets outside these samples still have an inaccessible room.
