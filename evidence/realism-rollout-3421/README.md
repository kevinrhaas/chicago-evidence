# Chicago 4D • Realism rollout

[PR #3421](https://github.com/kevinrhaas/chicago/pull/3421) combines the [original comparisons](../realism-trials-2026-12-27) with these follow-ups. Matched Chromium SwiftShader fixtures isolate the changes. The targets are dev only.

## T-4702 · Ground grain

| Original rotated texture | Contrast restored |
| --- | --- |
| ![First blend](grit-before.png) | ![Corrected blend](grit-after.png) |

Overhead, 4 m. [Measurements](grit.txt) include distance, wet and Confidence controls. The original unrotated reference has a standard deviation of 23.24. Rotation reduced that to 20.22. The new blend gives 23.32 and retains the broken-up pattern.

## T-4703 · Reflected light on a shaded street

| First bounce model | Incidence corrected |
| --- | --- |
| ![Backlit wall before](wall-before.png) | ![Backlit wall after](wall-after.png) |

The effect on the pale stone is subtle. The [sunlit control](wall-lit-control.png) should still be warm. With the synthetic brick wall facing away from the light, [measured false tint](wall.txt) dropped from 312,741 pixels to zero at x = 3.99 m. Repeat at 4.01 m across the grid boundary.

## T-4701 · Crossing room

[Comparison traces](crossings.txt) and [the standard 100 crossings](anticipation.txt). Four-way clearance at 60 Hz recovered to 0.709 m. At 24 and 25 Hz the trial falls back to the original choices. Other arrival patterns can still reduce separation, so this stays opt-in.

## T-4700 · Visit profile

Use Full detail on an eligible non-touch computer, then compare the same visit with realism=0. Save the same weather, time, position and camera angle. Smoke and street optics require Ultra. No physical device measurements or live audio judgments are claimed here.
