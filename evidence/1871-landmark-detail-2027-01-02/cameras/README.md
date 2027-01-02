# Interior geometry sweep

From a Chicago checkout with the T-4912 tests present, run both sweeps in Node from `chicago/4d`. No image decoder or WebGL context is required.

```sh
node /path/to/node-sweep.cjs profile
node /path/to/node-sweep.cjs grid
```

Append one or more of `gallery sherman palmer tremont` to select fewer buildings. The harness extracts fixture functions from `tools/test_interiors_landmark.mjs` and imports the page's own entry, walk grid and furniture selector. All furnished GLB assets and room lighting are loaded. Only the image materials are suppressed in Node. Real generated instance transforms, geometry and draw counts are measured using Three, conservatively counting the fallback draws of every active room batch. The probe records no sky, city, interface or graphics processor times. Use the separate browser evidence for final pixel inspection and renderer submission counts.

- `profile` uses matching camera positions from the browser, plus pans in two-degree increments, wide views at aspect 2.4 and vertical field of view 80°, and additional stage, aisle and gallery poses.
- `grid` takes a five by five grid in each selected auditorium, stage, dining or hotel public room, excluding points without a walkable cell in that room. For each point it tests twelve directions, three pitches and two cameras at 1.6 by 70° and 2.4 by 90°. It checks matrix and colour equality throughout 1° turns on the aisle, stage and dress circle. Additional 31-sample sweeps follow positions from `poses.cjs`, without simulating a detached walker.
- Both profiles independently test every enabled piece's expanded bounding box against the camera and assert the number of submitted instances for each model. Neither profile is a test of routes through the whole city.

The original measurements are in `profile.json` and `grid.json`. Replays write `profile-run.json` and `grid-run.json` in this directory. Within each record, `desktop` is Full and `chromebook` is Balanced. `n` is the number of sampled views. `total` counts the in-frame instances over those views with repetitions. `fail` counts any view over the tier's triangle or draw ceiling. `min` is the highest cost of keeping every in-frame piece at its coarsest geometry. `high` and `maxDraw` are the largest submitted triangle and draw counts. `drops` counts views where room selection dropped a draw. `nearRows` counts appearances of furniture with centres closer than 2.5 metres and `nearReduced` counts those appearances drawn at reduced detail. These pieces are still visible. `nNearHist` counts transitions among those objects during the tracked pans. Geometry changes are candidates for visual inspection. Timings reflect a shared software test host and vary on replay.
