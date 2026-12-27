# Matched views for [Chicago #3422](https://github.com/kevinrhaas/chicago/pull/3422)

Actual Chromium SwiftShader captures against dev 3b6be2076e46, with fixed camera, light and time per pair. The street edge is a test layout with the Booksellers’ Row model. The elm uses seed 22. The adult reconstructions do not establish historical likeness. For the methods see [Street details](https://github.com/kevinrhaas/chicago/blob/f2f415cd9953542d53702c1d846771b3bd0d2c03/chicago/4d/docs/STREET-DETAILS.md).

| Before | After |
| --- | --- |
| ![Street](road-before.png) | ![Street](road-after.png) |
| ![Ripples](rain-before.png) | ![Ripples](rain-after.png) |
| ![Elm](tree-before.png) | ![Elm](tree-after.png) |
| ![Branches](branch-before.png) | ![Branches](branch-after.png) |
| ![Frances Glessner](frances-before.png) | ![Frances Glessner](frances-after.png) |
| ![Otis Bardwell](otis-before.png) | ![Otis Bardwell](otis-after.png) |

The JSON summaries compare draw counts and a fresh reset. Road and portrait resets were exact. The tree reset differed in 101 of 576,000 pixels and the branch in 61. The mean absolute difference over all RGB channels was below 0.003 out of 255 in both. The log files record the tests, including the reverse-light and touch policy controls. No physical device performance claim.
