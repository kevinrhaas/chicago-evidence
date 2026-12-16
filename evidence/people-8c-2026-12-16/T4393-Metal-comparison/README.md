# T-4393 · Matched Metal walking replay

**Automated comparison verified against actual quarter-speed playback. Human visual review remains pending.**

The diagnostic uses a flat, straight walk in the original tool. The main H04 run used 152238c95 with the diagnostics patch. The follow-up uses exactly the same strip and unchanged scene data with the six renderer modules from 632711712201c827dd34efe2debd7ae0a7be2187. Those bytes were verified against Git before serving on a private loopback port. No renderer or solver source was edited for these measurements.

## Contact results

| Measure | H04 reference | T-4393 |
| --- | ---: | ---: |
| Dressed events over 10 mm of paired travel | 1,867 | 1,085 |
| Near-ground swing | 1,246 | 653 |
| Landing | 432 | 432 |
| Release | 189 | 0 |
| Loaded support | 0 | 0 |
| Deepest sampled point below the plane | 5.795 mm | 2.529 mm |
| Worst per-foot p95 stance penetration | 5.538 mm | 2.529 mm |
| Maximum contiguous loaded travel | 0.000013 mm | 0.000015 mm |
| Events with >10 mm travel while the shoe was low at both ends | 750 | 0 |

The 8 mm band includes movement above the support plane. A reduced number of flags can mean that a shoe lifted out of the band earlier. For example, in John’s 30 Hz heel landing at frames 84–85, near-ground travel stayed near 42 mm while the minimum height changed from −3.62 to −3.19 mm in the reference and +1.66 to +1.35 mm in the candidate. The existing 4 mm turning test is independent of this straight fixture.

At low endpoints, the minimum sampled footwear height is below Y = 0 at both ends of an interval. The lowest vertex can change between samples. This comparison prioritizes ground contact for review and does not establish visible skating. Height includes the fitted actor, so results differ from gait-only and shared-crowd measurements.

## Residual shoe height

The loaded phase covers the interval from foot flat until heel lift. Across 11,995 synchronized loaded foot samples, the largest change in minimum shoe height was 0.000005 mm. The fitted walk retained a loaded height range from -2.529 to +0.025 mm. The lowest sample was on potawatomi_man_1812 (left shoe). The improvements near landing and release leave a residual loaded offset to investigate independently in the dressed walk.

## Per-event coverage

Of 1,086 source flags on the new build, 1,085 had a same-foot, same-rate, time-overlapping counterpart during playback. 1,083 had identical bounds. Every independent dressed event had an overlapping CPU flag. The reference 1,866 + 1 adjudication is a separate deliverable. The old source classifications have not been altered.

One CPU flag had no overlapping rendered segment. Charles Nelson's right shoe at 120 Hz accumulated 10.985 mm of horizontal motion on the CPU at frames 453–454 (C0468). Its minimum height at frame 454 was 7.979 mm in the probe and 8.072 mm dressed. That moved the endpoint outside the 8 mm band. See threshold-disagreements.csv and the paired C0805 clip for the corresponding baseline window. C numbers are local to a single build.

Comparing builds, 1,077 original rendered events still overlapped an event in the new build and 790 did not. There were 8 new-build intervals with no counterpart in the old rendered set. At the exact original event windows, the count above 10 mm with low endpoints changed from 750 to 0. The largest matched-clock change was 0.000000000 gait cycles.

The classification field records an automated comparison against the fully dressed walk strip's shoe coordinates alongside each Metal draw. It is independent of the visual_review field. That field stays pending until a person adjudicates how natural the motion looks. Missing support is blank in travel measurements. Video and trace review can disagree where clothing occludes the foot.

## Timing and integrity

All 35 actors ran at 30, 60 and 120 simulated Hz, including the three CPU cases with zero flags. All 22,155 frames were captured in order during simulated seconds 1–4. Both feet were sampled on every frame. The complete runs used the same replay controls with 0.8–4.2 s selected to include context. The 800 × 460 Chromium canvas used ANGLE Metal on Apple M5 Max. All runs had a visible page, no WebGL errors and passed the front, three-quarter and side controls. No adjacent JPEG captures were byte-identical.

Playback ranged from 0.24981× to 0.25017×. A separate published browser smoke run could overlap this pass. Of 22,050 recorded step intervals, 11 were over 10 ms later than the target interval at quarter speed. The largest was 39.03 ms late on reynolds_mary_1904_maid at 60 Hz, frame 128. None skipped a simulated sample. These are slowed review clocks and cannot establish sustained native 120 Hz presentation.

## Reproduction

Use inputs.json for the build and module hashes. The Mac evidence folder contains the local playback and verification scripts. The acquisition command is node replay.mjs --run within the reserved Metal window. It resumes missing combinations and supplies direct URLs when there is no CPU review event. The offline verifier is bash verify.sh. It independently rebuilds the flagged segments from recorded coordinates and checks each against the walk strip's own summarizer.

Use index.html for paired examples. Footage shows the same simulated frame numbers in each build with up to 0.2 seconds of context on both sides. The gridded floor is the world reference. Raw paths in the CSV files refer to the Mac evidence folder.
