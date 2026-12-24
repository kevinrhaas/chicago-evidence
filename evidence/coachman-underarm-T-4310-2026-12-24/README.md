# T-4310 (People H25): the coachman's underarm

Build: kevinrhaas/chicago dev 40cb762c6 plus branch claude/project-thread-25oxb9 (human-pits.js CAP / sinkShoulders).
Harness: tools/human_walk_strip.html, served from chicago/4d, Chromium headless with SwiftShader (a software renderer, not a device).
Body: nelson_charles_1904_coachman. Desktop: LOD0, 640x720 canvas, deviceScaleFactor 2. Phone: LOD1, 390x780.
Pose: the body's idle clip at 0 s, both upper arms turned out to the side (0, 20, 45 with elbow 60, 70, 40 elbow, 90 degrees), camera orthographic from the right side, 30 degrees behind, aimed at upperarm_r.
Builds: Nelson's own record, and two other people drawn on the same body (person keys coachman_test_a and coachman_test_b, which get the variation kit's builds).

Top row of each sheet: dev. Bottom row: the branch. The close-ups are the "arms down" frame.

CPU measure (tools/qa_human_underarm_raise.mjs, unvaried body): dev 236 mm2 worst at LOD0 (side 45, elbow 60), 108 mm2 at LOD1; branch at most 4 mm2 at LOD0, LOD1 at most 4 mm2 but side 135 elbow 60 (36 mm2, unchanged: skin under the jaw inside the standing collar, not the armpit).

Limits: software renderer; no device or GPU run; the grey wedge at the pit with the arms past about 70 degrees (the coat folding over itself) is unchanged.
