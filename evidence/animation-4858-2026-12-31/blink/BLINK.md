# T-4859 · A blink between frames

The lid curve includes 33⅓ ms of contact. A slower animation update could step across that entire interval. On a missed interval with a step of 70 ms or less, display contact for that sample only. The blink clock and the next blink keep their original timing. A held pose keeps its last sample. After longer pauses the renderer resumes at the current pose.

## Matched shot

The clip replays Mary’s 1904 LOD1 asset at 3 m on the idle clip in isolated Chromium WebGL. It uses the existing life animation and blink composition without an additional expression, with the camera following the midpoint of the eyes. Each run advances by a repeating 1, 2, 1, 4, 2 sixtieths of a second. The first view is at quarter speed and the enlarged repeat freezes on the frame where the lids should touch. On sample 1278 (42.633 s) the blink weight changes from 0.894 to 1.000. The two runs had identical gaze angles and weights on the other 16 samples. All 17 frame pairs recorded 26 draws, 56,970 triangles and 11 textures. This is a rendering study. Separate device and gaze reviews stay open.

## Replay

From a full PR checkout in chicago/4d, copy study.mjs, measure.mjs and perf.mjs into tools/ and place clip.py here. Copy the previous revision of renderers/web/js/human-life.js beside the new one as baseline.js. Set PW_EXECUTABLE to a Chromium executable. The clip also needs Playwright, Pillow, NumPy, ffmpeg and the Inter font paths in clip.py.

```sh
OUT=before node tools/study.mjs
OUT=after node tools/study.mjs
python clip.py
OUT=before node tools/measure.mjs
OUT=after node tools/measure.mjs
node tools/perf.mjs
node tools/test_human_life.mjs
```

## Observations

The real idle clip ran for 75 simulated seconds per sequence. The counts below are completed blinks reaching contact. Every blink retained its original onset and end. All changed samples had a new natural blink weight of exactly 1. Controls at 24, 30 and 60 Hz reached contact on all blinks before and after. The 12 Hz and long pause controls retained their original samples, including incomplete closure on long jumps.

| Updates | Before | After |
| --- | ---: | ---: |
| 15 Hz | 16 of 26 | 26 of 26 |
| 20 Hz | 8 of 21 | 21 of 21 |
| Uneven | 16 of 22 | 22 of 22 |

Node 24 medians were around 12 microseconds per idle tick, including the mixer, over 15 warm repetitions of 5,000 updates. This is a CPU check, no GPU timing. The new Otis LOD1 regression passed locally and failed on the old source. The complete suite needs the full checkout in CI.
