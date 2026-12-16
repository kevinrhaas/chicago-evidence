# H04 · Metal contact replay

**Automated comparison complete. Visual review is pending.**

Apple M5 Max · Chromium 153.0.8010.12 · ANGLE Metal · 800 × 460 · LOD0 · 152238c95 with the T-4290 diagnostics patch. The renderer and gait solver are unchanged. T-4393 is separate and does not reclassify flags or retune planted locks from these events.

## Scope

- 105 of 105 body and rate combinations. 22,155 consecutive recorded frames at 30, 60 and 120 simulated Hz. Both feet were checked in every recorded frame. Playback took 11.994–12.046 s for the three simulated seconds, or 0.24904–0.25012×. These clocks measure slowed playback. They do not establish real-time performance at the simulated rates.
- The full actor walked at its own pace on a flat grid. The probe recorded every frame at simulated times 1–4 s, after a 1 s lead-in. The same manual replay controls as the review links were used with the window widened to 0.8–4.2 s, avoiding repeated replays of overlapping intervals. Keyboard switches for side, three-quarter and front views were checked after each run. Each run passed the context, frame sequence, visibility, camera controls and resource checks.
- The browser skinned shoe vertices on the CPU alongside each visible Metal draw. The traces describe projected contact with Y = 0 in world coordinates. They cannot determine which vertices were visible through garments or adjudicate natural movement on their own. All visual verdict fields remain pending. We inspected representative frames to select these illustrations. They do not constitute complete visual review.
- capture-integrity.csv records the ordered frame hashes. Every JPEG was 800 × 460 with a matching replay-rate label. No adjacent files were identical. Each event was independently re-segmented from the dressed trace and verified against the original JavaScript summarizer.

## Results

- 1,866 of 1,866 CPU flags compared. Automated labels cover 1,245 swing, 432 landing, 189 release, 0 planted, 0 ambiguous, 0 threshold miss.
- 1,867 independently detected dressed-actor events. 1 occurred without any overlapping CPU event on the same foot and clock. 1,843 source intervals matched both frame bounds. 23 shifted at an edge, 0 overlapped multiple rendered intervals and 0 had no overlap.
- 24 per-foot samples disagreed about whether a matched pair existed inside the 8 mm band. 48 changed interval label, including 0 measured changes involving loaded support. Maximum phase difference was 0 cycles. Maximum dressed versus CPU lowest-point height difference was 0.237 mm.
- Maximum measured single-interval median movement on a loaded shoe was 0.000004 mm. The unchanged 4 mm turn test passed. The legacy 60 Hz left-foot sums were reproduced with the old strip sampler on 6b51c2c1a at 62 mm for John and 89 mm for Mary. On 152238c95 those whole-contact sums are 70 and 64 mm.
- 750 flags include over 10 mm of paired near-ground travel on intervals with some part of the shoe below the plane at both endpoints. 346 of these are labelled swing. Review these visually before treating proximity-only flags as false alarms. The lowest vertex can vary between endpoints, so this diagnostic does not prove the same surface slid on the floor.

## Reading the evidence

For potawatomi_woman_1812 at 30 Hz the right shoe at frames 76–77 produced a 73.275 mm swing event in the dressed trace. Its initial minimum height was 7.997 mm, with one paired point inside the 8 mm band. The corresponding CPU minimum was 8.055 mm, just outside the band. This difference did not involve steady loaded support.

Prioritize C1174 on potawatomi_man_1812, frames 55–56 at 30 Hz, for a landing review. The 45.073 mm of paired near-ground motion occurs at the heel strike boundary. Confirm whether that motion reads as a sweep before proposing any solver change. The kick and clearance study in T-4393 uses a separate build.

The CSV files retain every source flag and the separately segmented dressed timeline. The 8 mm band checks the same shoe points at both ends of an interval. Travel is their median horizontal displacement. A flagged event accumulates over 10 mm of measured displacement in one phase. An interval crossing a phase boundary stands alone. Missing support never contributes a zero sample.

Landing crosses swing into heel impact. Release crosses toe-off into swing. Swing is within near-ground motion, and planted means steady loaded support. The comparison requires overlapping measured intervals on the same foot, body and sample rate. A boundary shift retains its label only where the overlapping replay supports that classification. A crossing without matching data or sufficient movement is a threshold miss. Unresolved label conflicts are ambiguous.

- review-priority.csv ranks intervals with more than 10 mm paired travel where minimum height was negative at both endpoints. This queue preserves the phase classifications.
- cpu-event-verdicts.csv maps stable C-numbers to review.csv rows in source order, excluding the header. Total distances use the exact source time range. A correspondence may cover a different range.
- metal-events.csv records every event found independently in the dressed replay. metal-only-events.csv lists the no-overlap subset. The phase summary gives nearest-rank p95 and maximum per foot, phase and sample rate.
- replays.csv lists timing, maximum geometry discrepancies and sample counts. threshold-disagreements.csv lists support or interval disagreements. All distances are in millimetres. Source paths in the CSV refer to the parent raw evidence directory.
- The example images are direct captures. The short MP4s play native recorded frames at one quarter the simulated rate. They include 0.2 s of simulation before and after each marked span where available. View the full replay to judge motion. Contact measured alongside each draw is separate from human review.
