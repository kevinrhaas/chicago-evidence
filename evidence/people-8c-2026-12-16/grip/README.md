# H21 · Mounted rider grip experiment

The clean Mac checkout was 04a82cd10. The files used here match merged dev 152238c95. This standalone CPU experiment uses Node 22.24 and the existing project assets. Keep H21 open and wait for H20 before integrating. This code is separate from T-4393 and never writes into a checkout.

Run the command below from the repository’s `chicago/4d` directory. Set `GRIP` to the absolute path of the unpacked folder.

```sh
sh "$GRIP/run.sh"
```

The script confirms a failing hand check against the old solver, runs the proposed pose through the standard suite, then runs the coarse hand checks separately.

## Results

| Check | Original LOD1 | Prototype LOD1 | Prototype LOD2 |
| --- | ---: | ---: | ---: |
| Unchanged hands / 3,008 | 3,008 | 0 | 0 |
| Middle finger bend | <0.000015° | 96° | 96° |
| Rein through hand or glove / 384 | 384 | 0 | 0 |
| Fingertip or thumb through palm / 384 | 0 | 0 | 0 |
| Adjacent bare finger crossings, positive samples | 240 | 0 | 0 |
| Adjacent glove crossings, positive samples | 8 | 8 | 8 |
| Approximate p95 palm clearance | 5.07 mm | 3.16 mm | 3.28 mm |
| Maximum error to moving pelvis target | 0 mm | 0 mm | 0 mm |

The shipped 741 standard riding assertions pass before and after. The additional hand check returns exit code 2 on the baseline. The prototype passes that check. Neither result certifies the entire H21 ticket.

## Why this tests the rider

- In `renderers/web/js/riding.js` the standard mounted actor starts at idle and binds `createRiderPose`. The actor is external to the normal walking update loop in `humans.js`. The mounted update `poseRider` applies the pose, updates tack and then drapes the garments. The branch does not run carriage `driver-life.js`.
- `rider-pose.js` restores bind rotations before every solve. It reaches the wrists but leaves the fingers straight, and `saddleTargets.rootFrame` attaches the line at the middle knuckle. A perfect wrist-target check can still put the strap inside an open hand.
- `check.mjs` loads `tools/test_riding.mjs` in memory and confirms the live pose and tack sequence still exists. It samples the actual mounted solve and mesh. This is a test of the standard idle-bound rider path. Visitor-specific rigs and transfers still call for separate review.
- `rider-grip.mjs` changes only digit rotations and the last four rings of each real leather line. The little finger turns slightly without translating its joint. Each frame starts from the same bind rotations. Release restores every digit. This prototype reuses the mesh to test the path without patching the renderer. A production version should guide the original points before triangulation and avoid a second tube rebuild. Keep the change scoped to mounted riders because the general pose solver also serves boarding.
- `measure.mjs` records both hands on 19 bodies, 47 rider and tack combinations, four paces and eight phases. It tests each hand and available glove surface at the first phase of each pace, using dominant-bone skin triangles and the rendered line triangles. It compares the last segment at nine points to the palm and subtracts the 5.5 mm radius. This clearance estimate excludes mixed faces and does not establish a physical grip under load. Use `DENSE=1` for every phase.

## H26 remains separate

The normal configured rider uses LOD1. The coarse route in `riding.js` uses LOD2. The full LOD2 suite exposes a separate existing sidesaddle problem. In both runs Mary Flynn’s 1835 habit reveals 52 leg pixels in the overhead view at 1.4 m/s. The fixture allows 10. The full runs return exit code 1 at this assertion. Preserve this failure and the existing threshold.

```sh
LOD=2 node "$GRIP/check.mjs" --baseline
LOD=2 node "$GRIP/check.mjs"
```

The focused `--hands` option omits the unrelated body and dress assertions expressly to isolate the grip measurements. It is not the full suite. Evidence includes standard output for both LOD1 runs, the coarse hand summary and both coarse failures.

## Before production

Resolve the coachman’s residual adjacent glove crossings. Check the acquisition and release paths at 60 Hz including thumb opposition, tension, palm orientation and knuckle contact. Review matched close-ups, personalized hands, poses, switching levels, and arm extremes with H20. This experiment makes no result claim for tools, baskets, other poses, camera views or hardware performance.
