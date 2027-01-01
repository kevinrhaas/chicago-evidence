# People in motion · T-4862, T-4863 and T-4864

Three controlled before-and-after studies use the same models, inputs and camera on each side. The baseline is the movement code on dev at `7556a181c7cdde9fb5351886d51288b39ca2220e`. The comparisons isolate motion under controlled lighting. Full street scenes and physical device reviews remain separate.

## T-4862 · A skirt comes to a stop

A sudden stop used to lose most of its effect on a fast display because the simulation capped acceleration in just one frame. Carry the unused part of the stop into the next short frames, with the same upper limit as a 30 Hz stop. Clear it when the walker moves away or the solver resets.

With Mary Reynolds's 1904 maid model at LOD1 and the upper body held still, measure forward hem travel 300 ms after a 1.2 m/s halt. At 120 Hz it rose from 7.72 to 36.79 mm. The 30 Hz reference remained 36.81 mm. Alternating 1/120 and 4/120 second intervals gave 36.74 mm. The moving gait clip uses a separate pose sequence sampled at 120 Hz. All 46 pairs have the same draw count and triangle count.

The focused skirt braking and turning tests passed. The full skirt suite needs Frances Glessner's LOD0 asset, which was unavailable locally. An exploratory substitution of her LOD1 asset showed the same contact jitter before and after this change. Leave the canonical asset and assertions in place for CI.

## T-4863 · When a companion slows

A two-person group on a straight route slows from 1.25 m/s to 0.50 m/s for one second. One person used to advance 0.50 m while playing 1.25 m of the walk cycle. Use the group's actual speed for the forward part of the stride, preserving lateral movement. Keep the cycle continuous as the group speeds up again.

In the matched 1835 replay the animation and route both advance 0.50 m in that second. Three vertices of the same shoe stayed within 12 mm of the ground in both replays from 0.20 to 0.40 s. Their median displacement along the street changed from 150 mm backward to 1.4 mm forward. This is a measurement of one planted step. The clip renders the existing low-detail mesh with its vertex colours under neutral light.

- `node tools/test_crowd_stride.mjs` passed for all 35 non-fixture LOD3 models. It now tests a yielding pair alongside the solo checks across three sizes and three speeds.
- `node tools/test_crowd_cards.mjs` passed 7,549 checks.

## T-4864 · Breathing on the carriage box

Changing pace once rescaled all elapsed breathing time. The chest could rush through a series of breaths during a short stop. Advance the breathing cycle by each frame's duration at the current rate. Keep the driver's seeded timing, head turns, grip and road movement.

On the 1904 seated driver at 30 Hz, the largest change in the local shoulder angle between consecutive frames fell from 0.4420° to 0.0373°. The driver still breathes at rest. `node tools/test_driver_life.mjs` passed, including hand and glove checks at all four levels of detail.

Independent replays covered 30, 60 and 120 Hz and five minutes of irregular frame intervals. The six breathing bones accounted for all local rotation differences. All 799 paused frames held their poses.

The full skirt, party, crossing and driver transfer runs need the complete checkout in CI. These comparisons do not establish device performance or close any independent visual review.

## Replaying the studies

Use the Chicago 4D working tree at the PR head as `integrate/` and a second copy of the baseline as `merged/`, both rooted at chicago/4d. The scripts here are measurement and capture tools for a workstation with the exported models, Three.js, Playwright, Chromium, Python with Pillow and FFmpeg. Set local browser, dependency and font paths to match the workstation. The automated regressions live in the code PR.

- Copy cloth/film.mjs to tools/ in a copy of integrate named fabriclab. Place the baseline human-skirt.js alongside the new module as skirt-old.js. Run `OUT=proof node tools/film.mjs >proof.log` from fabriclab. Use cloth/make.py in a sibling hemvideo directory. The final capture is proof.log. The initial film.log is a framing pass.
- Run crowd/crowdflow-repro.mjs from tools/ with the baseline crowd.js available as crowd-base.js next to crowd.js. The captured before.json and after.json are included. Use crowd/render.mjs with the input directory and installed Three.js path. The sole measurement script expects the captures in a sibling crowdflow directory.
- In a copy of integrate named cablab, put driver/replay.mjs in tools/. Run `DRIVER_LIFE_MODULE=../merged/renderers/web/js/driver-life.js node tools/replay.mjs >old.log` and `node tools/replay.mjs >new.log`. Use driver/cabvideo as a sibling of cablab and run its make.sh. Run `node breathcheck/run.mjs` alongside integrate and merged for the independent stress replay.
