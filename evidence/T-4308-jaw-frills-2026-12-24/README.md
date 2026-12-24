# T-4308 (People H22): John's collar under his jaw, the maid's strap frills

Build: kevinrhaas/chicago dev 11838e15d plus branch claude/project-thread-2vmeyh (human-collar.js clearJaw/offHead, human-trim.js evenWeights).
Harness: tools/human_walk_strip.html served from chicago/4d, Chromium headless with SwiftShader (software renderer, not a device). `shots.mjs` steps the strip's manual clock, then lays additive bone turns on the walk or stand pose as tools/test_human_neckwear_motion.mjs builds them (turn: a 70 degree look, reach: right arm forward, up: left arm raised). `ba.sh` renders dev's human-collar.js/human-trim.js (top row) and the branch's (bottom row).
Desktop: LOD0 (Full tier at 1.5-10 m), 720x810. Phone: LOD1 (Balanced tier), 585x1170. Each person drawn with their own record and variation.

- desktop/phone-john-collar: before, the underside of John Glessner's jaw ran into the top of his high shirt collar and their triangles crossed in a torn white line under the chin. After, the collar's sides are drawn down to just under the jaw (3 mm), so the chin lies over a clean collar edge. The front, round the tie's knot, is left as cut (drawn down it bared the knot).
- desktop/phone-mary-frills: before, on a reach or a raised arm the maid's gathered apron frill crumpled into a jagged white mass at the shoulder. After, it bends round the shoulder as one strip.

CPU (tools/test_human_neckwear_motion.mjs): Mary's frill creases on a raised arm 83 -> 30 (LOD0), 57 -> 19 (LOD1); through-share of the frill over the bodice stays under 2%. John's collar creases on a turn 42 -> 43 (within the record's tolerance); collar lift on a turn unchanged.

Limits: software renderer; no device or GPU run; John's collar still meets the jaw jaggedly on the far side of a wide look and under the chin at the front; Mary's bib at LOD1/LOD2 and Kate's bib at LOD2 unchanged.
