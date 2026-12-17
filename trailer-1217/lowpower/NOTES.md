# Low-power PC check, 2026-12-17

The PC is DESKTOP-UVTF1F0 (Bill-class): an i5-10400 with Intel UHD 630 graphics and 7.8 GB of RAM. Free RAM was often only 90–900 MB because other apps were open.

The build tested was branch `claude/project-thread-utvb8e` (head 3cb8d1344, draft PR 3019), routed over live dev at `dev.chicago.polecat.live/4d/dev/` (dev 7d59e0cfc). The harness serves the branch's changed files over dev with Playwright `context.route`. Harness: `harness/drv.mjs`.

Browsers:
- **Edge 158 (64-bit):** fresh InPrivate profile, CDP 9222.
- **32-bit Chrome 159:** CDP 9223. The `pc_32bit_check` run used its own instance on 9224.

## 1904 happy path

| | Edge 64-bit | 32-bit Chrome |
|---|---|---|
| Launcher → Play here → ready | 213 s (cold, fresh profile; a 503 at start reloaded itself) | 164 s |
| Peak memory | renderer 2007 MB private, Edge total 4037 MB, GPU process 2243 MB, free RAM down to 89 MB | VM 3027 MB at ready, peak VM 3300 MB, private 1751 MB |
| Walk on Prairie Ave | north 12–17 fps, south 8–12 fps | similar |
| Freezes while walking | **5.9 s + 1.1 s once**, walking south just past Glessner (n≈-3282..-3319). It did not repeat on a second pass. | 3.7 s + 2.0 s at the end of the south walk; 1.9 / 1.0 / 1.2 s on the north walk after a reload |
| Person card + "Tell me your story" | OK (Alice Hamlin Glessner; `story-2.png`) | OK (`story32c.png`) |
| Go to (Pullman, Kimball, Field) | all on the Prairie Ave street or sidewalk | Kimball and Field: same |
| Step inside Glessner | the door opens onto a black void (pre-existing, because 1904 has no interiors); the jaunt's courtyard is the way in | not repeated |
| Jaunt "The Glessner Household", 2 stops | OK; 1.0–1.4 s long tasks at start | OK |
| Carriage (Glessner brougham) | OK; 1.3 s hitch at start; Get out OK | OK |
| pageerror / context loss / crash-guard reload | none / none / 0 | none / none / 0 |

Cause of the freezes: the 32-bit profile `chrome32/prof-walk2.cpuprofile` shows synchronous shader program links. The stack is `getProgramParameter` inside `setProgram` → `WebGLProgram.getUniforms`, under `program-warm.js` `warmedDraw`. One case is a skinned person's first draw (`computeBoneTexture`).

`warmedDraw` waits only until the material's *current* program is ready. A second program variant of the same material can still link synchronously on first draw: skinned, instanced, or with a shadow or fog permutation.

This was there before the branch. It is not a small fix.

## pc_32bit_check with branch files

Run with `ROUTE_BRANCH=1`; result in `pc32/`. **3/3 pass**, with 32-bit Chrome confirmed (weak check) and 1 transcoder thread:

| Run | Ready | VM |
|---|---|---|
| 1904 | 217 s | 2956 MB |
| 1904 | 180 s | 2912 MB |
| 1871 | 382 s | 3187 MB |

## 1871 interiors (Edge)

- **Ready:** 448 s, with very low free RAM. A transient 503 on `walk/js/fire-crowd.js` came from the dev server.
- **Crosby's Opera House:**
  - Census: drawnMax 60 (the lowMem ceiling) and furniture 31.
  - From the dress circle, at the side and the back, burst screenshots are stable.
  - Strafing along the dress circle: the furniture-dropped count stayed at 13 the whole time, with no changes. No chairs popped.
  - No audience at 4:00 PM, so people popping could not be checked.
- **Palmer House:**
  - The double street doors open as a pair (`palmer-doors*.png`).
  - Guest stair, measured as camera height per frame: 5.2 m climbed in about 2.3 s at 1.8–3.2 m/s with no stalls, then an eased landing. The eye's per-frame step is 0.17 m (one riser), but the camera glides over it. Pass.
  - The first attempt started inside the wall at z = -11.6. That was my placement, not an app problem.
- **Couch Place:** the alley wagons stand with hitched horse pairs (`couch-1.png`, `couch-2.png`).

## 1933 / 1893 (Edge)

- **1933:** ready 180 s.
  - Peak total 3591 MB, renderer 1804 MB, GPU 1703 MB, free RAM at least 377 MB.
  - Fair people are real figures, not blocks (`midway-people-1.png`, `midway-close-1.png`). Women wear the 1904 wardrobe (long skirts, boaters), which `LIBERTIES.md` records as borrowed.
  - Walking the Midway plaza: mostly 45–60 fps, with one 1.0 s hitch.
- **1893:** ready 105 s.
- **Skyline:** no blue lines across the skyline in 1893 or 1933 from the ground up to 190 m. The haze band grows in smoothly (`sky1933-*.png`, `sky1893-*.png`).
- **Sky Ride cables** at a distance alias into dashes (`sky1933-low.png`). This is cosmetic.

## Other notes

- `data/residents_1904/own_words.json` returns 404 on "Tell me your story". The code handles it ("no file is none"), but it shows as a console error.
- After ending the 1904 jaunt, the clock chip kept the JAUNT lock and 9:00 AM.
- The "Unable to use Pointer Lock API" console errors are a harness artifact, not app errors.

## Re-check on the new branch head 7283ad189

Three commits landed on the branch while I was testing:

- 06bad635a: on a stair the eye follows the slope of the flight.
- 40a597232 and 7283ad189: alley wagons draw within 40 m at their mid model.

I reloaded 1871 on Edge with them routed in:

- **Ready:** 315 s.
- **Palmer guest stair:** the camera climbs 5.2 m in about 2.1 s at a steady 1.6–3.7 m/s. Frames on this PC were 80–175 ms at that point, so each frame steps up to 0.5 m. Any remaining unevenness is the frame rate, not the risers.
- **Couch Place:** the wagon and its hitched pair look the same as before (`couch-b-1.png`).
- **Memory, same tab after the 1933 and 1893 loads:**

  | | Renderer | Edge total | Free RAM |
  |---|---|---|---|
  | New head | 2850 MB | 5470 MB | down to 48 MB |
  | Earlier 1871 run (old head, after 1904) | 2438 MB | 5203 MB | down to 17 MB |

  Both readings come from a renderer reused across years, so they cannot show the wagon memory saving. A cold 1871 boot is needed to judge it.
