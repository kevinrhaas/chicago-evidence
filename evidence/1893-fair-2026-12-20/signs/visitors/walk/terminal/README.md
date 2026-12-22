# North from the Terminal, 1893

[The original plate](https://www.gutenberg.org/files/22847/22847-h/images/038.jpg) · [Walk the visitor services](../) · [T-4505](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4500-4749/T-4505-1893-terminal-promenade-match-the-refreshment-st.md)

Look first at the dark standard that crosses the left corner of the popcorn stand. The lamp is in the foreground. The pale plank box at its foot and the bench farther up the walk help put the kiosk in perspective. The cord in front of the counter belongs to the lawn. A paved path runs behind it to the open window.

| Detail from Arnold and Higinbotham, *Official Views*, plate 38 | Chicago 4D, July 1 at 9:15 a.m. |
|---|---|
| [![Terminal lamp and box with a bench and popcorn stand behind them](plate-38.jpg)](plate-38.jpg) | [![In-game view along the lamps toward the popcorn counter](match.jpg)](match.jpg) |

Click either image for the full-size detail. The photograph is public domain. The comparison uses the published renderer in Full detail with a narrower lens for this capture only. Its estimated viewpoint in local metres is E 4534.231, N −12011.746, 6.2 m of flight altitude. The heading is 344.5°, the pitch is −8.2° and the vertical field of view is 17°. The [wider view](plate.jpg) and [overhead view](layout.jpg) show the spacing more clearly.

The comparison supports the arrangement of the objects. Their dimensions, spacing, paint, lamp height, droop of the line, court finish and positions on July 1 remain estimates. The original shows a “Philadelphia Café” sign, striped shades and an upper railing in the background. The identity of that façade with the mapped Hayward Restaurant remains uncertain. The scene does not reproduce that façade or the precise positions of the visitors.

## Follow the walk

From the promenade east of Transportation, turn toward the popcorn window. The bench faces the crowd. Walk between the low line and the counter, then return around the west side. The rope ends before the junction so visitors can approach from the side.

| [Approach](aisle.jpg) | [Order window](window.jpg) |
|---|---|
| ![The bench at the edge of the crosswalk](aisle.jpg) | ![The seller and the popcorn window](window.jpg) |
| [Light standard and box](box.jpg) | [Lawn and return](ribbon.jpg) |
| ![Pale plank box and foot of the iron post](box.jpg) | ![Single cord and the clear route beside it](ribbon.jpg) |

A [second period view, plate 94](plate-94.jpg), also shows the low stakes and lines. The box’s use is unknown. The new fixtures use the existing night lighting. Compare [the walk by day](verge.jpg) with [the same walk at 9:15 p.m.](night.jpg) and [a closer view of an arc lamp](arc.jpg).

## Phone viewport

| [The approach](phone/plate.jpg) | [The bench](phone/seat.jpg) | [The stand](phone/stand.jpg) | [After dark](phone/evening.jpg) |
|---|---|---|---|
| ![Approach](phone/plate.jpg) | ![Pale bench with iron legs](phone/seat.jpg) | ![Booth across the lawn](phone/stand.jpg) | ![The lit arc standards](phone/evening.jpg) |

The desktop frames are 1152 × 728. The Light frames use touch emulation at 390 × 780. They show the app canvas in Chromium using software WebGL. The [night view down the row](phone/night.jpg) shows the lamps and light on the ground. The first phone captures taken with rendering paused between moves had incomplete skies. These phone frames ran with normal drawing between moves. The sky filled in, though lines remain visible in the night sky. These captures do not measure physical phone performance.

## Checks on the ground

Both detail settings passed the walk from the Transportation promenade up to the counter and around the west wall, in both directions. The regression also verifies that walking straight through the low cord stops the walker. All 483 registered lines passed both ways with 62 wall and landing checks, plus 32,797 samples on 277 visitors and staff per setting. The illumination and lamp tests found 506 walk lamps in three batches. The [before view](../refreshments.jpg) shows how the counter used to sit directly on the turf.

## Merge and test record

[PR #3179](https://github.com/kevinrhaas/chicago/pull/3179) merged to dev on December 22, 2026. [Merge commit 9e325c7369](https://github.com/kevinrhaas/chicago/commit/9e325c7369c5c0cd706e431234ee2eae46f06594) contains the promenade. The four local repository partitions passed 1,887 steps. All 13 PR checks passed, including the [eight-part gate](https://github.com/kevinrhaas/chicago/actions/runs/51061393449) and [moving frames and memory release](https://github.com/kevinrhaas/chicago/actions/runs/51061393547). The first memory-release job timed out. Its retry passed, as did all 35 checks locally.

Each published browser run below used the same [feature revision](https://github.com/kevinrhaas/chicago/commit/e8776ad27e1e949659b6f4b2feb88ed57a68ecca). Counts include setup checks repeated per run.

| Stages | Desktop 1280 × 800 | Mobile 390 × 780 |
|---|---|---|
| 1–4 | [324 passed](https://github.com/kevinrhaas/chicago/actions/runs/51061515777) | [325 passed](https://github.com/kevinrhaas/chicago/actions/runs/51061569987) |
| 5–8 | [72 passed](https://github.com/kevinrhaas/chicago/actions/runs/51061533850) | [76 passed](https://github.com/kevinrhaas/chicago/actions/runs/51061589039) |
| 9–12 | [72 passed](https://github.com/kevinrhaas/chicago/actions/runs/51061550918) | [72 passed](https://github.com/kevinrhaas/chicago/actions/runs/51061607541) |
| 13 | [159 passed](https://github.com/kevinrhaas/chicago/actions/runs/51061479225) | [159 passed](https://github.com/kevinrhaas/chicago/actions/runs/51061625336) |
| 14–15 | [173 passed](https://github.com/kevinrhaas/chicago/actions/runs/51061497153) | [173 passed](https://github.com/kevinrhaas/chicago/actions/runs/51061644038) |
