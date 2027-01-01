# Checks after the merge

[PR #3549](https://github.com/kevinrhaas/chicago/pull/3549) reached [dev at 619026c060](https://github.com/kevinrhaas/chicago/commit/619026c0608edb6103b15ad2b460ca4985743d7c) after the [full gate](https://github.com/kevinrhaas/chicago/actions/runs/53178953179) and [browser checks](https://github.com/kevinrhaas/chicago/actions/runs/53178953222) passed.

The [plan check](merged-build.log) matched the earlier output. The merged build passed [92 tests](merged-checks.log) across landmark walking, inspection, surfaces, overlapping geometry and furniture models. These suites overlap with the 90 tests run on the working branch.

The matched gallery isolates the surface pass. A separate [seat-fitting change](https://github.com/kevinrhaas/chicago/pull/3548) reached dev before the merge. The camera probe repeated four Full desktop views on the merged code. [Sherman glass](sherman/desktop/1730/glass.png) and [Atkins’s gallery](gallery/desktop/1200/painting.png) matched the original PR images byte for byte. Two views changed where the detailed seats stand. Select **Show merged seats** on these desktop views in the offline gallery to switch between the revised PR and dev. The phone captures retain their original procedural models.

| View | Surface pass | Merged seat fitting |
|---|---|---|
| Crosby’s auditorium | ![Reviewed aisle](../images/wood-final/gallery/desktop/1200/curtain.png) | ![Merged aisle](gallery/desktop/1200/curtain.png) |
| Side box | ![Reviewed box](../images/wood-final/gallery/desktop/1200/box.png) | ![Merged box](gallery/desktop/1200/box.png) |

The combined change retains the same frame triangle totals at those four cameras. The [Full budget issue](../desktop/README.md) remains open. This check does not cover every merged camera, physical devices or a live street walk.
