# New takes, 2026-12-17 (Mac, real GPU)

Filmed from kevinrhaas/chicago `dev` @ 9fb6c2b53 with `tools/site_films.mjs --site --gpu --headed`
(Chrome, ANGLE Metal on Apple M5 Max), 1920x1080, `--detail full`, Ultra on (`ultraState.drawn` true,
6144 shadow map), 24 fps, virtual clock. Frames re-encoded from the JPEG frames at CRF 12
(libx264, slow, yuv420p, BT.709). Each take has its contact sheet (`-sheet.jpg`) and the exact
job it was filmed from (`.job.json`, replayable with site_films' queue).

| take | year / time | camera | length |
|---|---|---|---|
| 1812-land-low | 15 Aug 1812 08:20, fair | low glide 9 m -> 7 m over the prairie toward Fort Dearborn | 9 s |
| 1893-fair-sweep | 1893 12:40, fair | Court of Honor / Grand Basin, 28 -> 39 m, gentle bank | 10 s |
| 1893-ferris | 1893 16:40, fair | west-side arc around the wheel, ~150 m out, 47 -> 53 m | 9 s |
| 1871-river-sweep | 8 Oct 1871 17:00 | eastbound along the main river, 38 -> 44 m, pitch -15 -> -13 | 10 s |
| 1904-photo-match | 15 Oct 1904 10:30, clear | HABS photo 1 camera (pitch 0, vertical FOV 41.1), 1.5 s hold then 19.5 m move to 18th Street | 8.5 s |
| today-pivot | 1893 15:30, UI on | lagoon shore -> Palace of Fine Arts, Today window open; weather: overcast, then rain | 12 s |
| 1933-firestone | 1 Jul 1933 22:00, clear | descending push 35 m -> 11.5 m onto the lit Firestone sign | 7 s |

1904-photo-match extras: `-frame0.png` (full-size still from the solved camera), `-frame0.jpg`
(frame 0 of the film), `-side-by-side.jpg` (frame 0 next to
`prairie_1904_v1/research/public/glessner-habs-photo-01.jpg`). Camera: E 1327.876, N -3185.304,
bearing 141.566, eye 1.8 m above grade, from data/reference_views/glessner_house/habs-01-northwest.json
by the same transform as photos-tab.js `spotTarget`. The photo has a rising front (principal point
y 823 of 1289); the render is a centred level camera, so its horizon sits higher in frame.

today-pivot was filmed against dev.chicago.polecat.live/4d/dev/ (same commit) because the Street
View key only answers the public hosts; Street View loaded (Google pano, Jun 2011, Museum of Science
and Industry).

## Batch 2 (2026-12-17): filmed from the fix branch

These six takes come from kevinrhaas/chicago `claude/project-thread-utvb8e` at 8dbbdde60 (the
build that puts the 1933 fair visitors on the real people rigs). It was published locally with
publish.sh and filmed with the same rig: headed Chrome on the Mac's GPU, 1920×1080, detail full,
Ultra on, name cards and target tag hidden. Each take has its contact sheet (`-sheet.jpg`) and the
exact job (`.job.json`).

| Take | Length | What it shows | Notes |
|---|---|---|---|
| 1933-midway-dolly | 9 s | A sideways dolly at 2.5 m past Ripley's Odditorium, Clif Wilson's Snake Show, Two-Headed Baby and Carter the Great | Filmed at 11:00, not 17:30: the fronts face ENE, so in late afternoon they are backlit and dark. No pops. |
| 1933-gm-chrysler | 9 s | A forward glide at 10 → 8 m down the fair road toward the GM tower | A Greyhound bus stays ahead in frame the whole take. Chrysler is off to the right beyond GM but does not read clearly. The flagged spikes are only lamps, a bench and a booth roof leaving the edge of frame. |
| 1904-coach-reshoot | 7 s | Charles Nelson's greeting at the Glessner house, same framing and hat tip | 10:25, weather fixed at wind 1. Nobody uses the left house's arched door or any other door (checked frame by frame). The lady stays on the right. |
| 1871-opera-inside | 8 s | Crosby's Opera House, from the dress-circle rail: a pan from the stage down to the parquet chairs | 15:30. No chairs pop. The house is empty, so there were no people to check. The only flagged spike is a wall sconce leaving the edge of frame. |
| 1871-palmer-stairs | 8 s | Palmer House: up `guest_stair` from the reception floor, round into the guest corridor, ending looking down at the chamber doors | 14:30. No clipping. **Flicker on the climb:** on the stair's left wall, the line where the wallpaper meets the plaster jumps from frame to frame (frames ~11–86); see `1871-palmer-stairs-wall-flicker.jpg`. |
| 1871-alley-team | 6 s | Couch Place at 2.5 m eye height, gliding past the alley wagon (alley_stand_1871_08) at E 417, N −185 | 15:00. **No team is drawn:** in 1871 the stand renders only the unhitched farm-box wagon, because standing horses are loaded only for 1835. The flagged spikes are passers-by and the wagon sweeping past. |

## Batch 3 (2026-12-17): dev at 85f641dae

These takes come from kevinrhaas/chicago `dev` at 85f641dae, published locally with publish.sh
and filmed with the same rig: headed Chrome on the Mac's GPU, 1920×1080, 24 fps, detail full,
Ultra on (drawn, 6144 shadow map), name cards and target tag hidden, weather set by hand to fair
or clear. Each take has its contact sheet (`-sheet.jpg`) and the exact job (`.job.json`); MP4s are
CRF 12, slow, yuv420p, BT.709, frame n = source frame n. Every take was checked frame by frame;
the pop detector's flags were all thin cables, lattice, lamps or walkers crossing the edge of frame.

| Take | Length | What it shows | Time / year | Notes |
|---|---|---|---|---|
| 1933-sky-ride | 10 s | Drone fly-through at 63–80 m: close past a Sky Ride tower, then along the cable span looking out over the fair and the lagoon; two rocket cars pass close to the camera | 1 Jul 1933, 16:45, clear | Smooth spline, eased ends. The view looks into the sun early on. A dark navy band sits on the horizon in every fair view (app artifact). Above about 90 m, or pitched up past about +20°, the sky renders black, so the path stays at 63–80 m. |
| 1904-pullman-match | 8 s | Photo match to Detroit Publishing det 4a08065 (Pullman house, 1729 Prairie): 1.5 s hold on the photo camera, then an 8 m push toward the house | 20 Nov 1904, 15:00, clear, bare elms | Camera from `pullman_house_1729_prairie/detroit_det_4a08065.json` via the photos-tab.js `spotTarget` transform: E 1368.364, N −3211.071, bearing 64.611, eye 1.6 m, pitch 0, vertical FOV 40.39° every frame. The photo's principal point is low (y 478 of 804), so the render uses a lens shift (`setViewOffset`, offset y −102) with the camera kept level. Season set to fall explicitly (the date alone left summer leaves). Extras: `-frame0.png`, `-frame0.jpg`, `-side-by-side.jpg` (against `loc_det_4a08065_pullman_residence.jpg`). Remaining mismatch: the photo's left side is open lawn; the render has a white clapboard house there, mostly outside the photo's crop. No coach house or placeholder in frame. |
| 1933-turns-approach | 8 s | Glide toward the Flying Turns entrance ending framed on its big lettered sign, Midway walkers around | 1 Jul 1933, 15:30, fair | Also filmed at dusk (20:25) and rejected: the sign is not lit and the light goes flat blue. The crowd differs from run to run. |
| 1933-turns-ride | 10 s | **Cyclone coaster**, on board (boarded through the real `transit:board` interaction): over the crest above the lake, banking toward the Midway domes, then diving down the track past the lattice | 1 Jul 1933, 15:30, fair | Chose the Cyclone over the Flying Turns: the Turns ride is mostly trough walls with empty sleds and no lagoon or Sky Ride behind. The car fronts show at the bottom of every frame; the cars are empty (no riders are drawn). The first 3 s are mostly lake and sky. |
| q-museum | 3 s | Field Museum north front, arcing crane move with the Sky Ride tower behind and visitors on the plaza | 1 Jul 1933, 15:30 | People are small at this distance. |
| q-church | 3 s | Second Presbyterian Church (Wabash and Washington), push and crane up past the brick block beside it, walkers on the sidewalk | 8 Oct 1871, 11:00 | The neighbouring brick block fills the left half of frame. |
| q-market | 3 s | North Market Hall, arcing move at 5 m with a lamp post wiping out of frame | 8 Oct 1871, 11:00 | **No people.** At 11:00 the only walker crossing the plaza dithers out as he reaches the hall (frames ~55–71, every run), so I kept a later run with the plaza empty. Lower runs at 2 m were hit by a horsecar driving through the camera. |
| q-stable | 3 s | H. J. Bennett's Livery Stable (State Street), a State Street horsecar passing under the camera, then onto the arched front | 8 Oct 1871, 11:00 | No horses at the stable: in 1871 standing horses are not drawn (see 1871-alley-team). Street trees frame the left and top. |
| q-elevator | 3 s | Galena Elevator on the river from over the water, a schooner at the wharf in front | 8 Oct 1871, 11:00 | The schooner's black yards look thin and detached from some angles. |
| q-printer | 3 s | The Tribune building (Madison and Dearborn), a horse and carriage and walkers in the street | 8 Oct 1871, 11:00 | A gentle move; a longer arc ran into the building at the corner. |
| q-school | 3 s | Central High School (West Monroe Street), push and crane up across the open lot | 8 Oct 1871, 11:00 | One walker only. |

Other things I saw on this build: after a long teleport the 1871 sky turns black until
`weather.refresh()` is called (all the 1871 shots refresh the weather in setup). Go-to viewpoints
for several 1871 structures put the eye inside a wall corner (North Market Hall, Bennett stable,
Galena elevator). Wood's Museum was not used for q-museum: its blocky sign figure reads as a
placeholder.
