# Chicago 1871 interior route evidence

These checks operate on all 14 authored landmarks in `interiors/landmarks/1871.json`. The granary, church galleries, hotel corridors and other named spaces count as rooms according to their plans. The front and rear O'Leary cottages share one record but have separate entrances. The checks do not cover procedurally generated buildings.

## What the results mean

* `routes.json` contains one round trip per modeled room. It uses the prepared entry with period furniture and dressing. A four-neighbor search starts on the outside threshold of each street door. Each destination is a free point near the room's center at its own finished floor height, including raised platforms and sunken rooms. Routes avoid ending on stairs.
* The walker starts at a threshold with street doors open. It runs at 60 updates per simulated second to the room and back. Every accepted step must reach its intended coordinates and floor height. Separate checks cover door closure and both directions of each stair flight, including landings. Common route segments are also checked with the collision provider.
* `extra-routes.json` repeats a building from each street door missed by the main routes. The five runs across four buildings include the second First National Bank entrance. `drawn-routes.json` repeats the two churches with alternate model placement. These repetitions add coverage without adding unique rooms.
* The visibility checks read the saved turns, verify doorway crossings, room-to-room connections and lengths, then test the room culler at the destination at eye heights of 1.66 and 1.68 m. Distances are horizontal walks on a 10 cm grid. The atlas shows the main set with furnishings hidden.
* The gallery comparison counts inspection records, compares metadata and lamps, and checks moved pieces with the room culler, packed picking and inspection occlusion. This tests hit boxes. It excludes pixel visibility, animated doors and decoration outside the picking model.
* These are headless simulations with a terrain stub. They exclude the approach from the pavement, live crowd movement, input comfort, visual quality and frame rate. The separate Chromium checks exercise the atlas itself.

## Reproduce

Use Node 24 from the checkout's `chicago/4d` directory. Set `D` to the absolute path of the directory containing the scripts and HTML template. These commands write into that directory. The inspected source was revision `68ef3873e835fed4a39e8406a4579c481ee52009`.

```sh
set -eu
D=/absolute/path/to/evidence
node "$D/room-audit.mjs" > "$D/routes.json"
node "$D/room-audit.mjs" --extra-doors="$D/routes.json" > "$D/extra-routes.json"
node "$D/room-audit.mjs" --drawn second_presbyterian_church_1871 st_michaels_church_1871 > "$D/drawn-routes.json"
for prefix in '' extra- drawn-
do
  node "$D/check-routes.mjs" "$D/${prefix}routes.json" > "$D/${prefix}visibility.json"
done
node "$D/summarize-routes.mjs" "$D" > "$D/route-summary.json"
node "$D/atlas.mjs" "$D/routes.json" "$D/1871-rooms.html"
```

For a comparison with an earlier run, pass the directory containing those earlier `routes.json` and `extra-routes.json` files as a second argument to `summarize-routes.mjs`. The supplied `previous` folder records the main run before the gallery wall change and the first supplemental run. The optional gallery comparison uses the previous revision's modules. The last command requires Playwright and Chromium at `/usr/bin/chromium`.

```sh
node "$D/summarize-routes.mjs" "$D" "$D/previous" > "$D/route-summary.json"
BASE=$(mktemp -d)
git archive e1ea58e827de32de20655103dd8e2acb2c7970f9 interiors/lib | tar -x -C "$BASE"
node "$D/check-gallery.mjs" "$BASE/interiors/lib" > "$D/gallery-changes.json"
node "$D/check-atlas.cjs" "$D/1871-rooms.html"
```
