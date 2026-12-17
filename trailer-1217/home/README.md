# Home-page films (batch 4, 2026-12-17)

These films are for the home page. Two show riding and driving, for the "Talk to the town. Ride it. Drive it." section. Two are 1893 fair tiles that replace the duplicate Republic tile.

**How they were filmed**

- Rig: the same as `../takes-ultra/` — kevinrhaas/chicago `claude/project-thread-utvb8e` at 59affdc8c, published locally, headed Chrome on the Mac's GPU, 1920×1080, `--detail full`, Ultra on and verified (drawn, 6144 shadow map), name cards and target tag hidden, virtual clock.
- Encoding: 24 fps, CRF 12, libx264 slow, yuv420p, BT.709.
- Every film has a `-sheet.jpg` contact sheet and a `.job.json`. The job's `state` field says how the scene was set. Riding and steering go through the app's own interactions (`fleet:helm` → `pilot`, `api.pilot.drive`, `transit:board` → `board`), all under the virtual clock inside the film.

| Film | Length | What it shows |
|---|---|---|
| **drive-boat** | 10 s (240 f) | 1871, 8 Oct 15:30, fair. The visitor is at the helm of tug `v1871_main_stem_030` in the helm's chase view. The visitor steers east down the main river toward the Clark St bridge while it swings open, with real rudder input through `api.pilot.drive`. In view: moored side-wheel steamers, the warehouses and people on the quays. |
| drive-boat-overhead (alt) | 10 s (240 f) | The same tug and helm, in the helm's own `overhead` view (about 68 m up, pitch −85°), passing through the south channel of the swung Wells St bridge. This is the top-down angle that was asked for. It reads flat, though (see below), so I would use the chase take. |
| **ride-aboard** | 10 s (240 f) | 1871, 8 Oct 15:30. The visitor stands on the Clark St bridge's east walk as a northbound N. Clark St. horse car trots up. The visitor boards through `transit:board` → `board`. The boarding step plays over about frames 110–155 and puts the visitor on the front platform beside the driver. From there the passenger's own view looks out over the team as the car rolls onto the bridge between the bowstring trusses, with steamers at the quay to the right. |
| ride-aboard-chase (alt) | 10 s (240 f) | The same boarding, then the ride's chase view from about frame 165. The car crosses the bridge seen from behind and above. |
| **1893-midway** | 9 s (216 f) | 1893, 1 Jul 12:30, fair. A low glide (2.4–2.6 m) and pan along the Midway Plaisance: the Turkish Village bazaar and Street of Constantinople stalls with their dome and minaret, across the promenade, ending on the German Village gate with its eagle and tower and an attendant at the gate. |
| **1893-states** | 10 s (240 f) | 1893, 1 Jul 12:30, fair. A glide west at 6–7.5 m along the south frontage of the Avenue of State Buildings. It passes the New York Building's arched front (with its flag and stair) and ends on the Pennsylvania Building's Independence Hall clock tower, with New York and the row beyond in frame. A few visitors walk the paths. Of the six state-houses modules, this row (Pennsylvania, New York, Massachusetts, Vermont, Maine and Missouri) is the most built-out stretch. |

## Things in the build that look wrong

- **No wake behind 1871 boats.** Neither the tug nor the fleet hulls draw a wake or bow wave, in either view. This is why the overhead take reads as a static boat on flat water.
- **The overhead drive view is tilted and flat.** The helm's overhead camera keeps the boat's heading up, so the river and quays run about 20° off the frame. At about 68 m the brown water and quays have little detail. It needs a wake, and perhaps a lower or angled "drone" option.
- **Swing-bridge pivot pier.** The centre pier of the Clark and Wells bridges shows as a crude dark flat pentagon slab with a pale disc on top, low on the water (drive-boat, all frames).
- **A grey plane on the water.** A large flat grey quad lies on the river along the south quay near Clark St (drive-boat, right of the tug). It looks like a dock deck or apron with no edges or piles.
- **The boarding step goes through the car.** While the board-way eye steps onto the platform (ride-aboard frames ~125–140), the camera passes through the dash and the driver's body. It then lands very close to the driver's face (frames ~140–155) before settling on the passenger view. The hood edge stays at the top right of the passenger view.
- **The Midway is nearly empty.** FAIR-PEOPLE.md puts 237 walkers fair-wide, so the Midway shows only a few people even at midday. The stalls carry the shot, but it does not read as a crowd.
- **The 1893 sky is black after a teleport** until `weather.refresh()` runs. Every 1893 setup here calls it after the teleport. Without it the stills come out with a black sky.
- 1871 helm: a hull that overlaps a moored boat can't turn ("another boat"), and Wells St bridge's fixed approach stops masted craft ("the bridge is too low for her masts"). That is correct behaviour, but a visitor can easily get stuck at the quay.
