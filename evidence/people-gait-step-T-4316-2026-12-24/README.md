# T-4316 (People H31): each person's own step, and a child's first step bounded

Cloud container, Chromium headless (SwiftShader), kevinrhaas/chicago branch
`claude/project-thread-fmupn3` against dev `8a8d672fc`. No device run.

## What changed

- `human-gait.js`: every grown person takes a step of their own length, drawn once from their id
  (`CARRIED.step`, x0.96 to x1.04 at the same pace), so their cadence moves the other way.
  Children under fifteen keep their age's step (see Limits). crowd-body.js's shared walk bake
  keeps the population's step (`ownStep: false`).
- `human-gait.js`: a first step from standing lifts a foot no higher than the cycle's own deepest
  swing knee allows. Where the first step fell in the cycle decided how far the knee folded
  (a toddler's to 71-76 deg in the gait bench).

## Films (before = dev, after = this branch)

`tools/human_walk_group.html` (new test page) sets a rank of people off on the same frame;
`tools/film_walk_group.mjs` films it with the page's manual clock, one JPEG per kept step.

    node tools/film_walk_group.mjs --out /tmp/wg/after-desk --w 960 --h 540 --seconds 8 --every 2 \
      --query "assets=mahoney_patrick_1835,bardwell_otis_1835&n=8"
    node tools/film_walk_group.mjs --root <dev checkout>/chicago/4d --out /tmp/wg/before-desk ...
    phone: --w 390 --h 780 --query "assets=mahoney_patrick_1835,bardwell_otis_1835&n=4&zoom=1.7"

- `group-desk.gif` / `group-desk.mp4`: 8 men, 8 s, 15 fps (GIF 8 fps), before | after.
- `group-phone.gif` / `group-phone.mp4`: 4 men at 390x780.
- `group-desk-8s.jpg`, `group-phone-8s.jpg`: the last frame.

## Measurements

Cadence over 5-25 s, from the page's gait phases every 1/30 s (`phases-30s.json`):

| group | before: range, SD (steps/min) | after |
|---|---|---|
| 8 men, two bodies | 102.6-117.7, 4.28 | 99.5-115.7, 5.75 |
| 16 men, one body | 102.6-117.9, 3.30 | 99.5-115.9, 4.64 |
| 16 women, two bodies | 107.6-123.3, 3.40 | 104.4-121.3, 4.76 |

Pairs on the same beat (offset under 0.03 cycle for at least half of 3-25 s): 16 men 4 of 120
before, 5 after; 8 men 0 of 28 before, 1 after.

Gait bench (`tools/test_human_bearing.mjs`, gated, fixed heights per body): ten walkers set off
together, 1 pair in step before, 0 after; a crowd of 40, 5 of 39 neighbour pairs before, 2 after.

First step from standing, highest knee in the first 1.5 s, 16 people per child body, gait bench
(`tools/test_human_gait.mjs`): before toddler 71-76, girl 67-71, boy 69-74; after 67-68 for all
three. In the town walk (walk strip, 6 people each) the fold is small: toddler 65-69 before, 65-67 after;
boy 64-66 before and after. No picture: nothing a visitor would see.

## Limits

- In the town, people's heights already spread their cadence, so a group that sets off together
  was not falling into step on dev: same-beat pairs sit at chance before and after (a pair of the
  16 men lands within 0.01 % of one cadence by chance and stays in step). The step widens the
  spread (SD 3.3-4.3 to 4.6-5.8 steps/min), still under published between-adult spreads.
- The first-step knee fold is large in the gait bench and small in the town walk, which starts
  its walkers differently.
- Children keep the population's step for their age and height. Moved by a step of their own, a
  boy of eight going down Kimball's stoop brushes a nosing with his swinging shoe for a frame up to
  69 mm deep (ids `#0-#5` of `qa_human_ground_trace.mjs`: dev 20-46 mm, a 4 % step 18-69 mm; the
  gate allows 50 and passes one pinned id).
- Found while sweeping ids (dev too): going down the stoop, a planted heel lands up to 146 mm
  inside the riser behind it for five frames at some steps (dev: private, id `#7`; this branch:
  John Glessner `#2`, and Mary Reynolds `#2` on the 1871 plank edge, 164 mm). 1 of 24 runs on dev,
  2 of 24 here; the gate's pinned ids pass. Noted on T-4315.
- A run that stops in flight still jumps the pelvis up to 10 mm and an ankle up to 35 mm at some
  phases (Otis at 3.6 m/s, `test_human_gait.mjs` pins a phase that passes). That is the stop
  itself, independent of the step, and belongs to starts and stops (T-4314).
- Cloud renders only (SwiftShader); no phone hardware run.
