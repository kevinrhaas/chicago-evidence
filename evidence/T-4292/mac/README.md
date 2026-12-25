# T-4292 on a MacBook's own graphics: 1871 fire-route face pages, dev against PR 3240

25 December 2026 (UTC). MacBook Pro, M5 Max, mains power. Chromium (Playwright), headed, `ANGLE (Apple, ANGLE Metal Renderer: Apple M5 Max, Unspecified Version)`, 2560x1440 buffer, fixed pacing.
Recorder: `checks/routes.mjs` of `evidence/people-mac-2026-12-24` at `10d79283`, unedited except `ROOT`. It stands at the Court House (fire clock 01:30) and pans ±30° on a 25 s cycle: 20 s warm-up, 60 s Full, 15 s, 60 s Ultra, 15 s back at Full. Counts are `api.photoFaces()`.

- before: dev `e95d28ba2`
- after: PR 3240 branch `claude/project-thread-xraitu` at `cfa5d7302` (its merge base with dev is `87d8ca1e3`, three dev commits behind the before)

| 1871 fire route | uploads (full / ultra / back) | repeat uploads | evictions | pages, bytes, limit, capable | fps Full / Ultra (p95 ms) | page errors |
|---|---|---|---|---|---|---|
| Dec 24 baseline (dev `40cb762c6`) | 10 / 107 / 112 | 1 / 86 / 91 | 6 / 103 / 108 | 4, 22,369,624, 4, yes | 26.6 / 25.1 (50 / 50) | 0 |
| dev `e95d28ba2` | 12 / 100 / 111 | 3 / 78 / 89 | 8 / 96 / 107 | 4, 22,369,624, 4, yes | 26.8 / 24.9 (49.9 / 50) | 0 |
| PR pass 1 (`pr/`) | 8 / 55 / 62 | 0 / 40 / 47 | 4 / 51 / 58 | 4, 22,369,624, 4, yes | 25.7 / 23.6 (50 / 50.3) | 0 |
| PR pass 2 (`pr-pass2/`) | 9 / 54 / 61 | 0 / 39 / 46 | 5 / 50 / 57 | 4, 22,369,624, 4, yes | 26.7 / 24.7 (50 / 50.1) | 0 |
| PR, counting pass (`pr-diag/`) | 9 / 57 / 64 | 0 / 42 / 49 | 5 / 53 / 60 | same | 26.6 / 24.9 | 0 |
| PR, counting pass (`pr-diag2/`) | 9 / 59 / 66 | 0 / 43 / 50 | 5 / 55 / 62 | same | 26.7 / 24.5 | 0 |

| PR, other routes | uploads (full / ultra / back) | repeat uploads | evictions | pages, bytes | fps Full / Ultra (p95 ms) | page errors |
|---|---|---|---|---|---|---|
| 1904 Prairie Avenue | 1 / 4 / 4 | 0 | 0 | 1 at Full (5,592,406), then 4 (20,971,522) | 72.8 / 61.4 (16.8 / 16.9) | 0 |
| 1812 Fort | 4 / 4 / 4 | 0 | 0 | 4, 22,369,624 | 25.0 / 21.7 (50 / 58.3) | 0 |

## What the counting passes show

`checks/routes-diag.mjs` is the same recorder with a read-only wrapper on `PhotoFacePages.prototype.flush` (no repo file changed). Per flush it counts the distinct pages asked for within the sharp range, and for each page asked for sharp while not resident, how long since it was last asked for sharp.

- Sharp pages asked for in one flush: 0 in 1636 flushes, 1 in 1737, 2 in 722, 3 in 124, 4 in 28, never 5 (pass `pr-diag2`, 4247 flushes). The four slots are never over-asked.
- 63 sharp pages arrived wanted but not resident, against 66 uploads. 14 were first-time pages. Of the 49 returns, none had been away under 5 s; one 5.5 s, 32 between 10 and 30 s (a cluster at 24 to 28 s, the pan's period), 16 over 30 s. 16 distinct pages were wanted sharp over the run.

So the reloads left on this recorder are pages coming back after the pan or the passing crowd had taken their wearers away for 10 s or more, not pages swapping every few seconds. The recorder stands still while the crowd runs past; the PR's model walk moves with the crowd, which is why it predicts about 6 and this shows about 47.

## Pictures

`*/route-1871-ultra.jpg` are single stills taken after the Ultra minute; `dev/faces-1871-ultra-dev.jpg` and `pr-pass2/faces-1871-ultra-pr.jpg` are crops of the nearest faces. Near faces carry features in both. A still cannot show a pop; no film was taken.

## Limits

- One pass on dev; four on the PR (61 to 66 uploads).
- Background load: Spotlight was indexing the two new worktrees during the dev pass and PR pass 1 (load average 5 to 8). Another thread's short interior shoots overlapped the start of the 1904 pass, possibly PR pass 1, and twice `pr-diag2` (`overlap-1871.log`). `pr-pass2` and `pr-diag` ran with no other shoot.
- The before is dev's tip, three commits ahead of the PR's merge base (T-4319, a changelog fold, T-4310).
- Room furniture hosted on R2 does not load on a locally served build.
