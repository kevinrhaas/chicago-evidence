# Replaying the room views

The local viewer uses the project’s own Three.js renderer, landmark model, plan, light bake and kit. It loads an individual building without town geometry. The test adapter fixes the base elevation and sends the camera to plan coordinates after preparing the entry. A camera pose records x, z, the x and z to look toward, the floor height and the pitch in degrees. Each camera has a 70° vertical field of view and an eye height of 1.66 m. The renderer advances for 90 ticks before reading the frame.

Run from a checkout of [the reviewed commit](https://github.com/kevinrhaas/chicago/tree/68ef3873e835fed4a39e8406a4579c481ee52009/chicago/4d) containing the web assets. Set D to the absolute path of this evidence folder. The local run used Node 24.19, Playwright 1.62.1 and Chromium 154 at /usr/bin/chromium with SwiftShader. Make Playwright available to the script. A separate throwaway directory for its dependencies keeps them out of the repository.

```sh
set -eu
export BASELINE="$(mktemp -d)"
git archive e1ea58e827de32de20655103dd8e2acb2c7970f9 interiors/lib | tar -x -C "$BASELINE"
npm install --prefix "$BASELINE" --no-package-lock playwright@1.62.1
export NODE_PATH="$BASELINE/node_modules"

for variant in wood-base wood-final
do
  for profile in mobile desktop
  do
    for place in bank store court exchange second michael gallery cottage barn galena pump palmer sherman tremont
    do
      node "$D/capture.cjs" "$variant" "$place" "$profile" 12:00
    done
    ONLY=glass,step node "$D/capture.cjs" "$variant" sherman "$profile" 17:30
  done
done
```

The output goes under `replayed/`. The bank, two churches, theatre, two civic buildings, store, three hotels, grain elevator, pump house, cottage and barn all use noon views. The second Sherman series uses gaslight. The 17:30 comparison takes its earlier two images from the immediately preceding clear-glass pass. That pass named the first pose `setting`. It used the same coordinates, time and light settings. The earlier close view of the theatre box was taken separately. The browser or hardware may give slightly different results across runs.

The earlier noon views replace the contents of `interiors/lib` with those at the parent revision. Both use the same viewer. The extra picking logic in the page runs only on inspection and never gets called by these camera probes.

Desktop uses 1280 × 800 at device scale 1, generated furniture and the 160-draw setting. Phone uses 390 × 780 at scale 1, touch emulation, procedural furniture and the 60-draw setting. Both load the same scanned surface array. This tests two presentation profiles. It does not benchmark a device. A view’s draw calls count the rendered frame. The maximum count in the entry census can be higher because it covers prepared batches and prior camera positions.

See [the route notes](routes/ROUTE-CHECKS.md) for the independent walking, visibility, picking and atlas tests.
