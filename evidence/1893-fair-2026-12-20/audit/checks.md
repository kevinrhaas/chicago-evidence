# Evidence and repeat checks

[Overview](README.md) · [Ranked findings](gaps.md) · [App gallery](views.md)

## Snapshot

The [app commit](https://github.com/kevinrhaas/chicago/commit/235fd0edcbc22212b7b314375990f12fd8a22583) was both the GitHub dev head and the deployed build prefix at review. The production code was unchanged. Three open changes were outside this snapshot. Recheck the relevant items after [surface treatment #3092](https://github.com/kevinrhaas/chicago/pull/3092), [audio, illumination and other scene changes #3071](https://github.com/kevinrhaas/chicago/pull/3071) and [Court tour directions #3084](https://github.com/kevinrhaas/chicago/pull/3084).

The [fair calendar](https://github.com/kevinrhaas/chicago/blob/235fd0edcbc22212b7b314375990f12fd8a22583/chicago/4d/renderers/web/js/fair-calendar-1893.js) defaults to July 8. Keep July 1 as a separate historical control. Cold Storage stands on both days. The build dates the Terminal express trains from July 3, an interpretation of “soon after” July 1. The caravels appear from July 7 with two inferred arrival dates. The Viking ship is deliberately shown on July 8 ahead of its documented July 12 arrival. Avoid using a July 8 screenshot as July 1 evidence for these features.

The [23 captures](captures.csv) are Full detail app canvas frames from Chromium software WebGL, 1152 × 728, 55° vertical field of view, requested 09:15, fair weather, with adaptive quality disabled. The test moved the camera directly, let the app update and requested a frame at each stop. Intermediate rendering was suppressed between captures. The views sample appearance and cannot establish sustained performance, exact historical perspective, walkability or the absence of loading artifacts. No historical photo was composited into the scene.

## Routes

Use Node 22 and the built 1893 data for the pinned commit from the 4D directory. Include the generated [picture index](https://dev.chicago.polecat.live/4d/dev/data/pictures/1893.json) for the matching build. The public URL changes with subsequent releases.

```sh
python3 tools/test_fair_walk_ends_1893.py
node tools/test_fair_routes_1893.mjs --json
node tools/test_fair_approaches_1893.mjs
```

| Check | Observed result |
|---|---|
| [Endpoint proximity](https://github.com/kevinrhaas/chicago/blob/235fd0edcbc22212b7b314375990f12fd8a22583/chicago/4d/tools/test_fair_walk_ends_1893.py) | Passed for 966 ends within 3.5 m or within the listed gate, landing and stair exceptions. |
| [Full routes](https://github.com/kevinrhaas/chicago/blob/235fd0edcbc22212b7b314375990f12fd8a22583/chicago/4d/tools/test_fair_routes_1893.mjs) | **Failed** with 19 of 483 lines stopping. The 57 named endpoint or landing checks passed. |
| [Targeted approaches](https://github.com/kevinrhaas/chicago/blob/235fd0edcbc22212b7b314375990f12fd8a22583/chicago/4d/tools/test_fair_approaches_1893.mjs) | **Failed** at the 60th Street subway approach. The separate continuation run found the same single failure in 24 approaches per detail setting. |
| Photo positions in the continuation run | 23 accepted in each setting. The Anthropology round trip to its adjusted position also succeeded. A collision-free standing position does not prove a clear view to every feature. |

The [main check script](https://github.com/kevinrhaas/chicago/blob/235fd0edcbc22212b7b314375990f12fd8a22583/chicago/4d/tools/check.sh#L5340) directly invokes the endpoint check. The two traversal scripts do not appear by name there. After the gate rules are resolved, run all three as regressions. A route that ends at an intentional barrier needs a defined stop on the public side.

The ordinary route test asserts after Full and the approach test stops on the first failure. In scratch copies, the audit collected both detail settings, ran the original walk logic with the [calendar](https://github.com/kevinrhaas/chicago/blob/235fd0edcbc22212b7b314375990f12fd8a22583/chicago/4d/renderers/web/js/fair-calendar-1893.js) set to July 1 before constructing context, and let the approach loop report failures individually. The default-date Full and Light runs and both July 1 runs agreed on the same 19 rows, reasons and rounded stop coordinates. The continuation did not turn either failing suite green.

[Walk numbers](walks.csv) are one-based feature positions in the [district files](https://github.com/kevinrhaas/chicago/blob/235fd0edcbc22212b7b314375990f12fd8a22583/chicago/4d/data/traces/fairgrounds/1893) including intervening paving polygons. Only line features were walked. Each direction starts independently. Coordinates use local east and north in metres. On the [diagram](stops.svg) gray shapes are indicative building parts. A highlighted line has a stop somewhere on it. The dot is the first forward stop and the reverse stop is in the table.

The [stop table](walking-stops.csv) gives the nearest wall edges within one metre, with distances to the reported position in parentheses. For diagnosis only, a separate Full simulation excluded the collision candidates within 0.37 m of either first stop for each affected line. Fifteen then cleared in both directions. Stony Island, northern pier and both South Inlet lines still stopped. This narrows down what to inspect. Keep the normal 0.34 m walker radius and collisions enabled for acceptance.

## Other checks that passed

These are targeted checks in the pinned checkout. They do not constitute the full application release suite.

| [Scripts under tools](https://github.com/kevinrhaas/chicago/blob/235fd0edcbc22212b7b314375990f12fd8a22583/chicago/4d/tools) | What passed |
|---|---|
| test_fair_crossings_1893, test_court_walk_1893 | 13 round trips totaling 1,689.7 m and 1,469.9 m of dry walking from the Elevated through the Court. |
| test_shoreline_1893, test_wooded_island_1893 | 5,602 dry wall samples and 34 island corridors with 3,451 plantings. |
| test_north_walk_1893 | 1,317 m to North Inlet and a 9,871.5 m Intramural round trip, 661 bents and 21 stairways. |
| test_state_pavilions_1893, test_foreign_pavilions_1893 | 36 state and territorial buildings with 46 approaches, 16 foreign elevations, Norway apron and New South Wales approach. |
| test_hall_interiors_1893 | 11 door views, 13,360 clearance rays and 17 halls in both detail settings. |
| test_ferris_ride_1893, test_fair_day_1893, test_fair_rail_runs_1893 | Fare, six landings, two turns, early exit, reduced motion, calendar bounds and dated trains, rail movement and the 1,248 m moving sidewalk loop. |
| test_prairie_walks_1893, test_south_walks_1893 | 31 Prairie block faces, 22,312 m in 16 south walks and 3,862 m in 22 Indiana walks. |
| test_downtown_fronts_1893, test_downtown_transit_1893 | 470 buildings in 30 tiles, 5,014 m along State and Wabash, 12 street bridge crossings and wharf approaches. |

## Reading the inventories

- [Exhibits](exhibits.csv) joins the published notes with the three district registers. It includes 209 district entities, Administration and five Basin landmarks. Multiple records can be parts of the same complex. The geographic labels follow data files. The Midway file also covers the southern grounds.
- [Comparison links](comparisons.csv) are exhibit-to-reference relationships. [Attached images](cameras.csv) are deduplicated by image ID across 42 attachments on 38 records. Image spots store local placement offsets. [Photo positions](photo-positions.csv) lists the resolved world coordinates of the 23 available visitor positions. The camera for an architectural drawing cannot be reconstructed from a ground position.
- [Neighborhood](neighborhood.csv) uses the street face’s survey flag in [the fair context](https://github.com/kevinrhaas/chicago/blob/235fd0edcbc22212b7b314375990f12fd8a22583/chicago/4d/data/context/1893.json). Later Sanborn readings need date checks. [City](city.csv) uses the two frontage arrays in [the downtown context](https://github.com/kevinrhaas/chicago/blob/235fd0edcbc22212b7b314375990f12fd8a22583/chicago/4d/data/context/1893_downtown.json). The generic flag identifies IDs beginning with `downtown_1893_front_`. It is only a sorting aid.
- [Period map](https://commons.wikimedia.org/wiki/File:1893_Worlds_Columbian_Exposition_map_by_Union_News.jpg) · [Flinn’s guide](https://archive.org/details/officialguidetow00flin) · [Official Views](https://www.gutenberg.org/files/22847/22847-h/22847-h.htm) · [Rand McNally city guide](https://archive.org/details/randmcnallycosbi00lawr) · [Research collection](https://github.com/kevinrhaas/chicago/blob/235fd0edcbc22212b7b314375990f12fd8a22583/chicago/4d/docs/RESEARCH/worlds-fairs/1893)
