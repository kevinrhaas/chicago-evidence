# Chicago 4D · Chimneys and corners

- On Light the 1871 mill smoke now forms at the mouth of the chimney before it drifts. In a test of two stacks from three directions, 260 of 441 original views had more than two pixels of sky between the rim and smoke. None did after the change. The billboards occupy 3.46% more total area in a ten-stack Light study, with the same draw and instance counts. Upper puffs can still separate. Balanced and Full are unchanged. Smoke shape and timing remain estimates under L-1871-landmarks-4629.
- Wheels now follow the straight and curved parts of a single step separately. At the first bend in the 1904 brougham route, a 50 ms step crossed 3 cm of straight road and 3.5 cm of curve. The right front wheel's road travel error dropped from 1.36 mm to below 0.001 mm. In 156,600 ordinary steps on 29 routes, 150 steps changed wheel rotation. Vehicle position, timing and steering stayed identical. Routes without known segments keep their previous calculation.

The comparisons isolate each motion. Device performance and whole-scene appearance remain unverified.

## [The North Chicago Rolling Mill](rim.mp4)

The 1871 view uses the real chimney coordinates, index and phase seed of the first blast furnace. The reference furnace follows the stages in its record. A study sky and the same camera at 75 m isolate the smoke. The graph shows the distance in pixels from just above the projected rim to the first pixel whose blue channel darkens by at least 8 out of 255. The 24 fps clip starts nine seconds into the cycle. A 111 px gap at frame 85 closes in the revised version.

The separate 384 × 240 probe uses one thin stack and one furnace, three azimuths and a full cycle of each at four samples per second. The area check measures the world-space width times height of the smoke planes over 1,320 phases per stack. It estimates the extra area to draw, without measuring GPU frame time. Each billow stays below twice its width in height.

## [Turning onto a bend](bend.mp4)

The camera follows the right front wheel of the shipped Prairie Avenue brougham against reference paving. The change is small enough that the graph is more useful than comparing a single frame. It measures cumulative absolute error in tyre travel relative to the expected road arc on an 18 m bend. The initial 21 pairs are pixel-identical. The remaining 40 pairs differ. The wheel now follows the distance on each side of the join. The carriage still makes a single movement in each 50 ms update.

The independent geometry probe includes clockwise and counterclockwise travel, a 1 mm straight, concave corners, variable radii and whole-lap wrapping. Both the standalone and combined builds passed 1,548 extra checks. The largest correction on the ordinary 30 and 60 Hz drives was 0.957 mm in a single step.

## Replay

Use Node 24, Playwright, Chromium with SwiftShader and the project's Three.js distribution. Set PW_EXECUTABLE to the browser path. Place the baseline chicago/4d directory from `1556876bc018675002a4ac82e8f2dcff9867d94c` at `base/` and the revised copy at `turn/` here. The recorded comparisons use these two versions. To repeat the optional compatibility check, place #3552 at `integrate/` using `14b2967f8dfa8598a26f6e51af4f7a67f9271d51` and its clean three-way combination with these changes in `joined/`.

```sh
node rimcheck/area.mjs
node rimcheck/render.mjs
node rimshot/render.mjs
node bendshot/render.mjs
node bendshot/verify.mjs
node routeaudit/probe.mjs
node routeaudit/probe.mjs --joined
mkdir -p follow
python motion.py
ffmpeg -f concat -safe 0 -i combine.txt -c copy -movflags +faststart reel.mp4
```

The compositor needs FFmpeg, Pillow, DM Sans and DM Mono. Adjust font paths locally. The MP4s use the WebGL frames directly and label the held frames and replays. The checks directory contains 13 local checks per build, including the changelog validator. Each new regression was also run against the original module and failed before the fix. GitHub runs the full gate separately.
