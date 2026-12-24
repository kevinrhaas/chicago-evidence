# Trailer update takes, 24 Dec 2026

19 takes for the trailer and home page update, added to the locked 17 Dec cut. That is the 18 jobs in
`chicago/4d/tools/site_films/trailer-2026-12/jobs-1224/` plus one second angle (`1893-fireworks-washington`).

Rig: `tools/site_films.mjs --site --gpu --headed --year <year> --view 1920x1080 --detail full`, one server per
year, Ultra on, name cards and target tag hidden. Built from `claude/project-thread-ntngja` at a351d9f8fc
(dev of 24 Dec plus the shot jobs), with `site/4d` from `tools/publish.sh`. 24 fps. Encoded with libx264
CRF 12, preset slow, yuv420p TV range, BT.709 primaries, transfer and matrix (the JPEG frames are converted from
full-range BT.601), faststart. Frame n of the mp4 is source frame n.

Each take has three files:

- `<id>.mp4`: the take.
- `<id>.job.json`: the final job: setup, start cue, keys. Re-run it with `site_films.mjs` to get the same take.
- `<id>-sheet.jpg`: 6 evenly spaced frames.

## The takes

| take | sec | what it shows |
|---|---|---|
| 1871-ball-game | 7 | Lake Park ball grounds, 29 Sep 1871, White Stockings v Boston. Low drone push in from short centre field toward the plate, rising from 3 m to 15 m. The batter hits and the fielders run, with the main stand full behind. |
| 1871-ball-stand | 6 | Dolly east to west along the front of the full main stand at head height, just over the crowd, backlit, with the west stand ahead. The game runs on the field beyond. |
| 1871-court-house-dome | 7 | Inside the Court House (7 Oct 1871, 11:00): slow crane up in the Circuit Court room, tilting from the floor to the domed ceiling and the oculus with the cupola above it. |
| 1893-balloon | 9 | The captive balloon on the Midway lifts off from its ground station, with its tether and the Chinese pagoda. The camera tilts up with it as it rises. |
| 1893-caravels | 8 | Low glide past the Santa Maria, then the Pinta and Niña, moored by La Rábida and the Agricultural Building. |
| 1893-court-night | 9 | The Court of Honor lit at night. Slow descent along the Grand Basin axis toward the Administration dome, with the Republic statue and the lit palaces. |
| 1893-ferris-night | 8 | Orbit of the lit Ferris Wheel at night, from 150° to 210° bearing, rising slightly. |
| 1893-illinois-night | 7 | The Battleship Illinois at night, dolly along her port side toward the bow. Searchlights; the Viking ship in frame. |
| 1893-wild-west-orbit | 8 | Buffalo Bill's Wild West, 14:30 show: orbit tracking the riders in the RACE, with the painted mountains, the coach and the Ferris Wheel behind. |
| 1893-wild-west-rail | 6 | The same RACE from the east rail at eye height. The riders thunder past while the camera pans. |
| 1893-wild-west-night | 6 | The 20:30 show at dusk from the west rail. The riders pass north to south and the camera pans with them. |
| 1893-fireworks-court | 9 | 4 July 1893, 21:03: the flag set piece in flame and bursts over the Peristyle. Crane up the Basin axis from behind the Republic statue. |
| 1893-fireworks-shore | 7 | 21:27: the Washington portrait and bursts, seen from the crowd on the Peristyle forecourt, with the lit colonnade in front. |
| 1893-fireworks-washington | 8 | Second angle: dolly out over the water toward the launch platform until the Washington portrait in fire fills the frame. |
| 1893-fireworks-finale | 7 | 21:59, far out on the lake looking back at the whole lit fair with the last set pieces and bursts. See the note below on the finale. |
| 1904-house-inside | 8 | Marshall Field house, 1905 Prairie Avenue, a June morning. The camera glides from the open iron gate over the walk and stoop, where servants are about, through the open front door and into the reception hall with its staircase and lamps. |
| 1933-chrysler-track | 6 | Chrysler test track: a 1933 sedan climbs and crests the HUMP on the west straight. The camera tracks alongside at its speed from outside the fence, with the GM tower and the Chrysler building behind. |
| 1933-dusk | 8 | A Century of Progress at 20:35: glide north up the lagoon toward the two lit Sky Ride towers and their cable span. Floodlit halls stand on both shores and the Loop skyline is beyond. |
| 1933-searchlights | 8 | The 24-light searchlight battery on the south shore at 21:30. Its fixed fan is seen broadside from the north-north-west, in a slow rising crane past the Travel and Transport dome. |

How the moving subjects are cued (all in each job's `start`, on the film's frozen clock, so a re-run gives the same take):

- Ball game: the stage clock is fast-forwarded so the hit lands mid-shot.
- Wild West: the show hour is reset and stepped to T s into the 72 s loop (RACE 38-55 s).
- Balloon: it waits for the balloon to land, then lifts off 1 s into the shot.
- Chrysler: frames are stepped until a test car (not the visitor's car) reaches 52 m along the west straight, just before the hump.

## What I saw wrong in the app

1. **1893 fireworks finale can't be reached.** The finale is keyed off the minutes and seconds of the end of
   the show, but time of day only takes `HH:MM`. 21:59 shows the last set pieces, not the finale proper.
2. **1904 built houses: the open front door shows black from outside.** On the Marshall Field house (and
   probably every photo-modelled Prairie Avenue house), the doorway of the open front door shows the model's
   dark backing from the stoop, not the hall. The hall appears only when the eye is inside, so walking in
   cuts from black to the lit hall in one frame (frame 149 of the take). The hall's rooms are culled in view
   from the stoop (11-14 rooms), so it is the shell, not the culling.
3. **1904 interiors are sparse and dim.** The generated mansion's parlor and library hold a few pieces each,
   and the reception hall reads darker than a June morning would.
4. **1893 Wild West night show has no arena lights.** At 20:30 the arena is lit only by the dusk sky.
5. **1893 fireworks: no crowd on the beach or lake shore.** People stand only on the Peristyle forecourt.
6. **1871 Court House: the Circuit Court room is empty and dim.** It has no court in session and no people.
7. **1893 Illinois:** the "signalling lanterns" of the job's description don't read. Only the searchlights show.
8. **Stills vs film:** `still` jobs do not refresh the weather or sky after a time change, so the sky renders
   black in stills at night. Films are fine because the setup refreshes the weather.
9. **1933 searchlights** are one fixed fan in a vertical plane along bearing 75°. Seen along that bearing it
   reads as a single beam, which is why the first-guess camera (looking east) showed a narrow beam. That may
   be fine (the ticket says the spread is not recorded), but nothing sweeps.

The first-guess 1933 dusk camera flew through the island Sky Ride tower; the final keys stay over the lagoon south of the span.
