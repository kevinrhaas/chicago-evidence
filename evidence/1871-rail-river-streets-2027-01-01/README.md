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
