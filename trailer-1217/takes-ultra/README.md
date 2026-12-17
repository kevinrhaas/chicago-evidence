# Locked trailer takes, reshot in Ultra (batch 4, 2026-12-17)

These are the 19 archive takes from the locked trailer (`chicago/4d/tools/site_films/trailer-2026-12/jobs/<take>.job.json`), reshot with the same camera and length and Ultra turned on.

**How they were filmed**

- Build: kevinrhaas/chicago `claude/project-thread-utvb8e` at 59affdc8c, published locally with `tools/publish.sh`.
- Rig: `tools/site_films.mjs --site --gpu --headed` in Chrome on the Mac's GPU (ANGLE Metal, Apple M5 Max), 1920×1080, `--detail full`, virtual clock.
- Ultra was on and checked on every controller: `ultraState.drawn` true, 6144 shadow map.
- Name cards and the target tag were hidden.
- Encoding: 24 fps, CRF 12, libx264 slow, yuv420p, BT.709. Frame n of the mp4 is source frame n.

Each take has three files:

- `<take>.mp4`
- `<take>-sheet.jpg`: a 4×3 contact sheet.
- `<take>.job.json`: the film job as it ran. Its `pre` list holds the eval jobs that set the state before it. To replay a take, queue the `pre` jobs and then the film on a site_films controller.

**Deviations from the locked jobs (the camera is unchanged)**

- Many locked setups end in an early `return` (for example `api.timeOfDay.set('daybreak'); return …; <Ultra tail>`). Because of that early return, Ultra was never applied in the archive render.
  - I rebuilt each setup from the 16 Dec archive's `reshoot.py`. I applied its state-restore rule per take (the `state` note), stripped the final `return`, and re-added the Ultra tail: hide cards, `setUltra(true)`, step, report.
  - For 1871 takes other than afire and barn, the setup also teleports to key 0, steps 6 times, calls `weather.refresh()` and steps 4 more times. That avoids the black-sky-after-teleport issue.
- The locked 1904-coach job uses an undefined `ch`. Its `pre` list now runs the archive's `char` and `find` evals first, with `window.ch = 'pa1904_glessner_john_j_c1900_charles_nelson'`.
- The archive's "default date" for 1871 was taken as 1871-10-08.
- The fire left over from barn and afire is cleared with `fire.set(null)` before the next work.

| Take | Length | State | Compared with the archive sheet |
|---|---|---|---|
| 1835-lighthouse | 96 f (4 s) | 04:40 daybreak | Framing matches. |
| 1835-tremont | 48 f (2 s) | 09:00 morning | Framing matches. |
| 1871-a_street | 72 f (3 s) | 8 Oct 14:12 | Framing matches. The crowd is different. |
| 1871-afire | 48 f (2 s) | Fire, 9 Oct 05:49 | Framing matches. |
| 1871-barn | 96 f (4 s) | Fire, 8 Oct 21:35 | Framing matches. |
| 1871-bleachers | 96 f (4 s) | aaWarm, 29 Sep 15:20 | Framing matches. The crowd is different. |
| 1871-deck | 96 f (4 s) | 8 Oct 17:05 | Framing matches. |
| 1871-firehouse | 24 f (1 s) | 29 Sep 15:20 | Framing matches. |
| 1871-goods | 60 f (2.5 s) | 8 Oct 09:10 | Framing matches. No people in frame, as in the archive. |
| 1871-hospital | 24 f (1 s) | 29 Sep morning | Framing matches. |
| 1871-park | 24 f (1 s) | 29 Sep morning | Framing matches. The pond now reflects pale sky instead of dark blue. |
| 1871-pier | 24 f (1 s) | 8 Oct 13:13 | Framing matches. |
| 1871-shoppers | 72 f (3 s) | 29 Sep morning | Framing matches. The black horse wagon at the left of the archive take is not there this time. |
| 1871-storefront | 30 f (1.25 s) | 8 Oct 10:40 | Framing matches. |
| 1871-walkEast | 84 f (3.5 s) | 8 Oct 14:27 | Framing matches. |
| 1871-wood | 12 f (0.5 s) | 8 Oct 10:40 | Framing matches. |
| 1893-republic | 96 f (4 s) | Default fair light | Framing matches. |
| 1904-cloudburst | 72 f (3 s) | Avenue and blue setups, rain, dusk | Framing matches. The lightning lands at about the same frame. |
| 1904-coach | 168 f (7 s) | char, find, 09:35 | The greeting plays. The passers-by differ, and one man walks through behind. |

Crowds and traffic are simulated, so they will not repeat exactly from one take to the next.
