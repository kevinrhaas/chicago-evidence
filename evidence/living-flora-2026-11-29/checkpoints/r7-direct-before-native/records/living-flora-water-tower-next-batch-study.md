# Water Tower lawn and low planting: next-batch source study

Read-only re-reading, 29 November 2026. App baseline: frozen R5 tree `277a9e0d96d3338a59a98e2e4fe1a7df8de58070`. This is a proposal for the next batch, not an R5 change, a complete placement audit or a new historical intake. No geometry, app source, index, reference, E checkout, browser/runtime, Native process, ticket or network was changed. The originals below were actually viewed using the static image viewer.

## Sources actually viewed

| Source and local reproduction | Identity, hash and grade | What the image supports | Limits |
|---|---|---|---|
| `chm_kurz_1866_chicago_water_works_lithograph`; `/workspace/work/tree-refinement-kurz-1866-waterworks.jpg` | Louis Kurz, *Chicago Water Works*, Jevne & Almini, 1866–67, CHM ICHi-06859. 1280×1006; SHA256 `dd842548cab13d3f2ef717b7270d9954acd351442f211c98d66ab6f5876517c2`. Existing source tier 1, public domain; cross-check/layout use. | The complete plate visibly shows an open approach before the tower, a low band of rounded ornamental vegetation in the lawn before it, young trees on its west/left side, and the separate pumping works beyond Pine Street. Clear walk/road approaches are part of the composition. | The source describes the works as designed/building; the tower was completed later. It attests the **depicted intended setting**, not that these exact beds survived to 8 October 1871. No species, exact bed outlines, plant count, spacing, mature height or measured ground dimensions can be read reliably. The tinted print is not measured foliage colour. |
| `loc_stereo_1s12375_water_tower`; `chicago/4d/data/sources/assets/landmarks_1871_t3689/loc_1s12375_water_tower_left.jpg` | P. B. Greene, *Water Works*, 1871 after the fire, LOC LC-DIG-stereo-1s12375. 1600×1662; SHA256 `fa813beebf89ee89bff37f9735d5cedbeb04fd8650f1c3501b88fca1ef94308d`, matching the committed registry/asset README. Tier 1, no known publication restrictions. | The iron railing on a low kerb survives across the foreground of the tower. The pumping works behind are roofless; the foreground is devastated and strewn with debris. A bare small tree/stem appears at the far right of the image. | It is an October–December **post-fire** observation, not the scene's pre-fire afternoon. It does not establish pre-fire shrub/tree absence. Low turf and bed edges behind the railing are too indistinct to measure; a bare stem alone does not distinguish fire damage, leaf fall or another cause. Its identity/location relative to the modelled grounds is unresolved. |

The cached `/workspace/work/tree-refinement-water-tower-reference.html` independently labels ICHi-06859 as the Kurz lithograph and links its gallery item `/view-item/801/`. Its caption gives the view northeast along Chicago Avenue. The cache and registry identify the reproduction; no new network retrieval or claim about an unavailable retrieval receipt is made.

`chm_ichi_05902_water_tower_1890` was read as an existing source record only. A matching cached original was not located in the bounded local file search, so this study does **not** claim to have viewed it. Its date is nineteen years after the fire; its registry cannot establish exact October 1871 planting even where it agrees with the earlier setting.

## What is accepted geometry, and what is still reconstructed

`data/structures/water_tower_grounds_1871.json` and its 1871 sidecar already define the open public ground, beginning at E1096.0/N1115.6 with bearing 0. The accepted ENU boundary is:

| Vertex | East | North |
|---|---:|---:|
| Southwest | 1096.0 | 1115.6 |
| Southeast | 1137.0 | 1115.6 |
| East bend | 1138.9 | 1129.0 |
| Northeast | 1144.3 | 1185.6 |
| Northwest | 1096.0 | 1185.6 |

This footprint is **inferred**, bounded by modern street lines; its existing placement uncertainty is 20 m. Its derivation explicitly says no survey of the 1860s lot is available. Keep that uncertainty. Coordinates here describe the accepted model, not a newly surveyed historical lawn.

The current 38 composition blocks are 33 iron and five limestone parts: railing/kerbs, with no shrub or garden plant geometry. Existing reconstructed openings are a 3.2 m south gap at E1114.4–1117.6/N1115.6 and a 3.2 m west gap at E1096.0/N1149.0–1152.2. Their exact placement and width are not measured from Kurz or Greene. No detailed interior path polygon is encoded by those five kerb runs; do not claim a precise retained path where the existing record only supplies gate openings and general access.

The tower's own existing placement is E1125.24/N1147.161, bearing 359.33°, with a 15.3 m square model footprint graded attested from HABS. HABS itself was not re-read for this study. Applying the renderer's bearing convention gives the model's ENU footprint bounds E1125.0611–1140.5390/N1147.1610–1162.6389. Those dimensions concern the structure; they do not solve the plants. Keep the tower, its approaches, railing, gates and pumping works fixed.

The accepted model therefore has space south of the tower, between the inside south kerb near N1116.05 and the tower's south face near N1147.16, and substantial open ground west of it. Kurz supports examining that southern/western setting for low planting. Neither viewed image supports a survey-ready bed polygon or a particular historical species there.

## Preserve the previous tree-placement work

The read dossier `docs/RESEARCH/tree-refinement-3833/README.md` belongs to merged PR #2443. Its retained local merge receipt records merge `ab845d41a7fc4139e10b87d26812bf078d41de74`; the qualified topic source was `0074377edc586090fde0d51eec53b72303fe85d2`. That batch moved 807 of 6,693 street stems without deleting identities and explicitly separated Kurz's intended setting, Greene's aftermath and the later photograph. It did not certify all crown/roof clearances or reconstruct exact historic gardens.

The next batch must keep those accepted positions and all existing Huntoon planting. Read-only census of the actual R5 data found **no street, named-ground or context stem inside the accepted Water Tower grounds polygon**. The 3,543 context stems use the `city-context.js:453–464` handoff IDs `context:1871:<record-id>`; their nearest stem to the tower's spared-circle centre is `context:1871:tree1871_9715` at E1270.24/N1043.37, 176.224 m away. Do not delete or move street trees by treating the post-fire photograph as a pre-fire planting census.

## The specific fire boundary to resolve next

The fire document's `spared` record marks **the Water Tower** at E1133.8/N1154.9 with a 12 m radius, supported by `conzen_2004_progress_of_the_chicago_fire` and its “Water Tower not burned” locator. That circle bounds E1121.8–1145.8/N1142.9–1166.9, encloses the tower footprint, and projects east beyond the accepted grounds. It is not evidence that every plant within twelve metres survived.

The actual existing stems inside this circle are:

| Route and ID | East | North | Radius from circle centre | Relative to accepted grounds |
|---|---:|---:|---:|---|
| Street `tree.04502` | 1143.85 | 1149.30 | 11.50489 m | About 3.01 m east of the accepted east boundary at that northing |
| Street `tree.04503` | 1144.63 | 1157.45 | 11.12616 m | About 3.01 m east of the accepted east boundary at that northing |

No context stem or any of the 24 Huntoon ground stems is in the circle. This is **not** a current green-garden finding: neither street stem is inside the grounds, and no low living-plant route exists there now. Their individual historical fire fates remain unresolved; the viewed photograph cannot identify these reconstructed street-tree individuals.

There is nonetheless a concrete model-policy question to carry forward. The actual pure `fire-map.js` returns `isSpared:true` and `catchAt:null` for both stems. `main.js:3049–3050` passes `engine.treeBurnt` to `streetTrees.setBurnt`; `city-fire.js:733–739` returns false when that catch minute is null. They therefore receive no **fire-driven** bare/char state, though ordinary seasonal changes still apply. A read-only isolated execution against actual source records is retained in `living-flora-water-tower-fire-map-proof.json`. Without the spared mask, the existing interpolation returns approximately 03:28 on 9 October for both places; that is model output, not an observed ignition time or authority to remove the structural exemption.

The grounds' existing research note says the grass and young trees burned. The photographed devastation is consistent with damage, but does not independently attest every grass blade or shrub. New low planting needs a scoped, honestly graded **vegetation-versus-surviving-structure** fire policy. Do not apply the twelve-metre structural exemption to new lawn/beds by accident, and do not globally bypass spared areas such as the Ogden grounds. Any adjustment to these two street stems requires its own bounded evidence review; R5 stays frozen.

## Conservative next-batch proposal

1. **Introduce the missing lawn route within the existing accepted grounds.** Clip only to that accepted polygon, subtract the tower/other structure footprints, kerbs/railing, actual street/walk surfaces and reconstructed access corridors connecting the existing gaps to the entrances. A safety margin and any connecting corridor width are engineering/reconstructed choices, not dimensions claimed from the pictures. Initially avoid changing any existing building, street, fence or tree data. Reuse the footprint's inferred location grade and state the unproven continuity from intended 1866–67 landscaping to pre-fire October 1871.

2. **Keep a bounded shrub proposal in the southern/western lawn study area, without declaring invented beds attested.** The original image is sufficient for low rounded planting as a reconstructed visual interpretation, but not exact plant counts or bed topology. Before selecting a small final bed layout, project the existing tower/grounds and compare their clear approach with the actual Kurz plate. Use no new tall tree or hedge screen to fill the view. Specific species require a separate valid period-practice source and an explicitly reconstructed choice; this study supplies none. Exact bed polygons, counts and species remain undecided rather than being invented by this report.

3. **Bind the condition contract before adding plants.** Before-fire/free-walk, mapped fire arrival, aftermath and rewind/reset must differ. New burned low planting should lose live biomass and leave bounded dry/charred ground treatment; the tower and railing keep their accepted survival. Precisely state the fate grade and scope; do not describe individual grass or shrub fate as observed by the photo. Preserve the existing scorch overlays rather than layering conflicting bright grass through them. Alternate seasons stay viewing reconstructions; burn state must survive graphics/season rebuilds and reset properly.

4. **Scale representation while retaining the same garden footprint and condition.** Full may carry close rooted blades and individual low crowns; Balanced reduces geometry; Light retains the low planting mass/ground reading and coarse gust without fine flutter. No season or fire state changes when quality changes. Require stable handover to textured ground, no new near-ring popping, fixed soil/roots, matching colour/shadow movement and the unchanged original draw/template/memory/performance ceilings. No particular new density or plant height is asserted by these source images.

The proposed first implementation boundary is one Water Tower grounds data/renderer addition, with declared liberties and a scoped fire policy, not a city-wide 1871 garden inference. The southern open model footprint offers a useful conservative start, but the actual bed layout remains a reviewable reconstruction. No request to enlarge the current frozen R5 batch follows from this study.

## Acceptance for that future batch

- Original images and source cards remain attached to their date limits and rights. Any new invented species/bed/shape/position appears in append-only liberties with its own grade; the earlier intended print is never relabelled as an October 1871 observation.
- Walking-height views from the existing Water Tower stand, the south approach and west gateway show unobstructed tower entrances, gates, walks and railing. Inspect whole plant/crown extents, not only root centres. The original PR #2443 trunk/furniture checks still pass with all existing identities retained.
- Compare live pre-fire, mapped arrival, aftermath and rewind/reset, including locations inside/outside the tower's twelve-metre circle. A photo of the fire aftermath must not be used to demand an empty pre-fire lawn, or vice versa. Check the two existing street IDs explicitly if their condition policy is changed.
- View spring/summer/fall/winter and Full/Balanced/Light on desktop and phone; judge the new low planting against the actual source's relative massing and clear approaches. Preserve geometry/ground contact, moving-frame/shadow agreement and stable distance transitions.
- Complete the original Native gate before each manual commit and the original published smoke/performance policies before merge. Image-gate obligations for any changed photo-gated structure still apply; do not certify a new plant layout with an unchanged building match alone.

The source-study receipt retains exact image/source/data hashes, actual-view ledger, grounds/gate/tower coordinates, all-route circle census and the pure fire-map proof. It makes no new placement, visual-release or historical-perfectness claim.
