### T-4921 · State Street viaduct

Paired Chromium WebGL renders of the Light meshes at 1050 × 600, with a plain ground plane and neutral lighting to isolate the geometry. The deck, railway, locomotive and North Water run use the 1871 data. The surrounding city and the deck texture are omitted.

| Location | Before | After |
| --- | --- | --- |
| Near Kinzie, looking along the rail | [2 m overhang](rails-before.png) | [Capped over the end post](rails-after.png) |
| Below the deck, North Water switching engine at 4:01:37.8 PM | [Stack through the girder](span-before.png) | [Clear stack](span-after.png) |

The viaduct retains the documented profile, road height, post spacing and walkable clearances. The 2 m strips previously used to build the rails did not line up with the posts. Rails now run between consecutive posts at 2.4 m on Full and 3.6 m on Light.

Four girders hung below the modeled deck. Their undersides stood at 7.65 m, cutting through the balloon stack at 7.809 m. Seating the girders within the deck leaves a 5 cm reveal below the fascia and puts the girder tops 5.5 cm below the planks. The undersides are now at 8.20 m, 39.1 cm clear of this locomotive. The taller 4.55 m stack would have 30.1 cm of clearance above the 3.349 m rail.

`node tools/test_viaduct_walk_1871.mjs` uses rays against the drawn timbers to verify both ends of both railings and the headroom over the track on Full and Light. The walk over the deck, passage beneath it and all 86 solid posts still pass.
### T-4923 · North Water switching engine

[Before](train-before.png) · [After](train-after.png)

Paired Chromium WebGL renders at 1050 × 600 of the Light engine on the North Water line. The isolated scene uses the 1871 rolling stock and a plain ground plane. The camera is about 126 m south of the engine with a narrow 3.8° field of view to show the wheel detail at distance.

The four driving wheels used to vanish with the small rods. Now they turn until the distant body, which has its own wheels, replaces the near body. Each locomotive in that distance band reuses four driver instances for 4,208 additional triangles. The rods and crossheads keep their original cutoff.

`node tools/test_trains_1871.mjs` counts the mounted wheels, rods, crossheads and both bodies one metre to either side of each cutoff, at 100 and 160 m on Light, 160 and 250 m on Balanced, 220 and 340 m on Full. The old renderer first failed at 221 m with zero drivers. All twelve views now pass.

### T-4922 and T-4924 · Drays and derricks

The first wagon and derrick from the 1871 wharf data are each rotated to heading zero at the origin. These Chromium views use a neutral plane and low angles to expose the joins. The camera is fixed for each pair.

| Object | Full | Light |
| --- | --- | --- |
| Dray bed, shafts and bolsters | [Before](dray-full-before.png) · [After](dray-full-after.png) | [Before](dray-light-before.png) · [After](dray-light-after.png) |
| Winch and stays | [Before](winch-full-before.png) · [After](winch-full-after.png) | [Before](winch-light-before.png) · [After](winch-light-after.png) |

The old bed had 28 and 38 cm gaps to the axles. The new underside is closed and attached at both axles. The derrick stays now end in timber. The horizontal drum enters the cheeks by 1 cm. Light retains its simpler upright drum, now seated on the sill. The cell counts stay at 562,215 triangles for Full and Balanced and 146,505 for Light. The two regressions fail on the original mesh and pass on the new one.

### T-4925 · Stationary arrival at the depot

The depot test uses an actual Great Central platform and simulated train and route availability. Before the change a visitor standing still could remain alone after the route became available. The same visitor now sees 80 passengers without moving the clock. The resolved paths are cached.

### T-4931 and T-4934 · Lake Park

![A sample of first-base positions and a grounder tracked from bat to catch](ballpark.svg)

Measured with the 4 PM lineup for September 29. The plot shows a section of the first-base strip and the first grounder, sampled at 10 ms intervals. All 1,393 standing guests keep their identifiers. The places in the grandstand and the published attendance figure are independent of this test.

| Standing area | Guests | Pairs closer than 55 cm, before | After | Closest pair after |
| --- | ---: | ---: | ---: | ---: |
| First-base line | 631 | 185 | 0 | 60.1 cm |
| Third-base line | 331 | 84 | 0 | 60.1 cm |
| Right field | 188 | 43 | 0 | 60.9 cm |
| Left field | 243 | 57 | 0 | 60.0 cm |

The ball center used to be 36.6 and 9.1 cm above the field at the two cues. It now reaches 3.7 cm, the ball radius. The catch ends at the planned 30 cm instead of 4 cm. The player test covers both grounders on all 16 home dates. The trajectories and spectator positions remain reconstructions.

### T-4929 and T-4930 · Gas lamps

[Before fire](after-null.png) · [Old at +13](before-13.png) · [Revised at +13](after-13.png) · [Rewound](after--1.png)

This isolated Chromium scene uses the existing street furniture, lettered glass and figure shader. The sphere is a neutral sample of the material that pedestrians, horses and vehicles use for night light. The lamp is the corner record at E842.10, N−402.80. The probe advances a test clock 13 minutes after the fire reaches that lamp, with no other lamps or firelight in the frame. This isolates the lost gas light and does not prescribe a documented clock time.

| State | Glass | Street names | Lamp contribution to the figure map (linear RGB) |
|---|---:|---:|---|
| Before fire | 1 | 1 | 0.504, 0.249, 0.060 |
| Previous build at +13 minutes | 0 | 1 | 0.504, 0.249, 0.060 |
| Revised at +13 minutes | 0 | 0 | 0, 0, 0 |
| Rewound before fire | 1 | 1 | 0.504, 0.249, 0.060 |

The rewound frame matches the old and new pre-fire frames byte for byte. The two-lamp test checks that an adjacent intact lantern keeps its name on Full and Light at the break threshold and afterward. The figure test checks an unchanged frame reuses the lighting map.

Run `node tools/test_figure_light.mjs`, `node tools/test_street_signs.mjs`, `node tools/test_lantern_glow.mjs` and `node tools/test_gaslight_1871.mjs` from `chicago/4d`.

### T-4933 · Shop signs

[Old frame 18](before-boards-18.png) · [Old frame 19](before-boards-19.png) · [Revised 18](after-boards-18.png) · [Revised 19](after-boards-19.png)

This Chromium fixture draws four sample boards with the existing paint and close-up code on Light. The boards are test labels and do not make a historical claim. Three boards fill the available rows of the close-up texture first. Then a fourth, nearer sign appears at the bottom. The camera stays still and the probe advances the clock by 200 ms per frame.

Previously the distant TRIMMINGS board kept reclaiming its place halfway through each fade. The nearest BOOKSELLERS board at the bottom stayed blurred. Between frames 18 and 19, 38,933 pixels changed on the upper board alone.

With the fix the distant board returns to its ordinary lettering, and the nearest gets the freed place. Frames 18 and 19 match byte for byte. The pool uses 396 rows in both versions. The regression also checks that turning back toward a sign during an ordinary fade still restores it.

Run `node tools/test_sign_closeups_1871.mjs` from `chicago/4d`.
