# T-4300 (People H14): talking lips, timed mouth shapes on the lips, Ultra's four faces

Code: kevinrhaas/chicago branch `claude/project-thread-e7rlr4` (commit 31739ae1c on dev 40cb762c6).

## What changed

- A talking person's own lips (`human-mouth.js` `lips`) now drive Full's articulated lip fields
  (H14, PR 3163) whenever no `speak()` is set: from the talk's syllables, from a voice's level,
  or from a reviewed timed line (H15, PR 3162) through `mouth.articulate(pose)`, which nothing
  received before. Lower lip follows the jaw, upper lifts a little, lips round or spread per
  syllable. Talk alone never takes the six symmetric fields (Balanced, or Full with no room).
- Ultra (strong computer that chose it) holds four articulated heads in 96 MiB
  (`PEOPLE_ULTRA.expressions`); Full keeps 32 MiB (two articulated, the rest six fields).

## Shots (this folder)

- `desktop-<head>-states-before-after.jpg`: neutral, greeting, smile, concentration, surprise
  while talking, frame 12 of 24, dev vs branch. `desktop-<head>-talking-before-after.{gif,mp4}`:
  all 24 frames of each state at 15 fps (the same clock in both runs).
- `phone-ryan_kate-talking-before-after.jpg`: Balanced, 390x780, pixel-identical by design.
- Build: dev 40cb762c6 (`git archive`) vs the branch, same assets. Route: a standalone
  `createHumanLayer` page (`shoot_talking_face.mjs`), one figure, fixed LOD 0, Full (desktop,
  640x640) or Balanced (phone). Chromium SwiftShader, no GPU. Voice level is a fixed
  deterministic curve into `mouth.say()`; expressions via `setEmotion(..., transition_s: 0)`.
- Limits: the figures are the bare assets with no person record, so no photo face, hair and
  facial hair only as the asset carries; studio light, not the town's. No GPU timing.
  Recorded host lines still carry no reviewed phoneme timings, so the timed path is shown by
  the test only (`test_human_face_articulation.mjs` section 6), not in these shots.

## Test numbers (`test_human_face_articulation-report.json`)

Six lod0 heads talking by syllables, by level and by a timed line: gums hidden by >= 1.93 mm,
lips >= 3.14 mm in front of the teeth, lips apart >= 0.93 mm, teeth drift 1.2e-15 m; face let
go and source geometry exact when talk ends. Ultra: four articulated heads (76.3 MiB used of
96 MiB); Ultra off: back to 32 MiB, farthest let go.
