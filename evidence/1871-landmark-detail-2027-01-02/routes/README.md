# Every furnished destination in the fourteen authored landmarks

[Summary](summary.json) · [Each room and its busiest view](room-views.csv) · [All directions](room-views.json)

A walker started at an exterior threshold, reached a free point in each of 270 planned rooms and returned by the same path. Five entrances required additional trips to exercise every one of the 29 street doors. Those 28 extra routes brought each furniture layout to 298 round trips. The procedural and detailed layouts reached the same targets by the same waypoints. Together they took 1,250,120 walker updates at 60 updates per simulated second.

The route uses the real furnished collision grid, the entry walk and a terrain stub. It checks doors open and shut, walks each of the 29 stair flights in both directions, verifies the building and room underfoot and checks portal visibility at two eye heights. The two O’Leary cottages have separate doors in one record. These results cover the authored landmarks. Street approaches, live crowds, manual input and comfort on a device need separate checks.

At each destination we installed the landmark with the generated collection, loaded its GLB geometry without images, settled the room lighting, and turned a 1280 × 800 perspective camera through eight directions. At 1.66 m eye height, 70° vertical field of view and a downward pitch of 10°, all 2,160 views passed. The highest triangle count was 499,998 in Second Presbyterian. Tremont House had the most draws at 97. No room draw was dropped. All 62,573 intersecting detailed pieces, counting repeated views, kept their fitted transforms, tints and lit material. The bounds margin also retained 291 pieces near the edges.

These are CPU geometry and visibility tests. The browser measurement in the parent directory counts actual renderer submissions. The room atlas photographs use separately chosen viewpoints within each room.

## Reproduce

Use a complete checkout of [the PR revision](https://github.com/kevinrhaas/chicago/tree/bfa7810602eff0c188a888499fb9cd9b300900e3/chicago/4d) with Node 24. Copy this evidence directory to a temporary location so replaying does not overwrite the archived measurements. Run these commands from `chicago/4d`, setting `D` to that copy.

```sh
set -eu
D=/absolute/path/to/routes
sha256sum -c "$D/room-sources.sha256"
for layout in drawn plain
do
  set --
  if [ "$layout" = drawn ]; then set -- --drawn; fi
  node "$D/room-audit.mjs" "$@" > "$D/$layout-routes.json"
  node "$D/room-audit.mjs" "$@" --extra-doors="$D/$layout-routes.json" > "$D/$layout-extra-routes.json"
  for setname in "$layout" "$layout-extra"
  do
    node "$D/check-routes.mjs" "$D/$setname-routes.json" > "$D/$setname-visibility.json"
  done
done
node "$D/room-views.mjs" "$D/drawn-routes.json" > "$D/room-views.json"
node "$D/check-room-views.mjs" "$D/drawn-routes.json" "$D/room-views.json" > "$D/room-views.csv"
node "$D/report.mjs" > "$D/summary.json"
```
