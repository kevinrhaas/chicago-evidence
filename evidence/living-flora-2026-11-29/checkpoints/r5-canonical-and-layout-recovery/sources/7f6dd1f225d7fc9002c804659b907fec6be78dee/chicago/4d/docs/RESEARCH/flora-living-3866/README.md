# Living flora: coverage and first integration

T-3866, owner request of 29 November 2026. Baseline Dev `465e548de4b47658b88e563a9ebed78e27b690a9`; prior tree batch PR #2443 is already merged. The four supported scene years are 1812, 1835, 1871 and 1904. This is a visible planting/motion/season batch, not certification of photorealism or completion of the citywide historical placement audit.

## Coverage inventory

| Year | Existing flora routes | First-batch responsibility |
|---|---|---|
| 1812 | Prairie, sand prairie, marsh, sedges/reeds/rushes/cattails, floating mats, wet woodland, riverbank timber, planted trees/shrubs, 14 household/company gardens and fields | Crops and canes join the shared gust. Wild woody climbers follow seasonal leaf growth and loss. Existing seasonal sowing/harvest recipes and dated woody crowns remain. |
| 1835 | The same natural communities, town remnant/ruderal vegetation, orchard/company garden trees, dooryard planting, 89 crop gardens | Preserve every existing planting, add the missing bounded Wabansia doctor's garden, and apply the same crop-wind and seasonal climber rules. |
| 1871 | Street and accepted ground trees; 3,543 context stems handed into that same grown-tree renderer | Correct world wind direction across yaw/scale while preserving all 807 street-tree clearance moves and all accepted Huntoon planting. The existing mapped fire clock burns these trees and resets them before the fire. |
| 1904 | Parkway/pictured/context trees, 150 front lots and 141 back lots: shrubs, trees, creeper, bedding, kitchen crops, lawns | Existing backyard crop rows use the shared crop grower and gust. Seasonal ornamental planting keeps its own recipes. Grown tree/shrub wind follows the same direction. |

The natural-flora manifest already implements its 15 low-plant forms, six woody forms and 26 inflorescence shapes; no existing form is silently dropped. Shared species across communities are ecological reuse. Garden crops, ornamental shrubs, wildflowers, reeds, grasses, trees and vines have different support and growth rules; they are not all treated as one leaf material.

## Conditions and graphics

- The scene's own date and historical identities stay authoritative. Alternate seasons are declared viewing reconstructions, not observations of weather on an unrecorded day. Dated tree leaf-out/loss retains stable supporting wood. July-native vine fruit and shrub bloom must not survive into the wrong viewing season; intentionally seasonal ornamental recipes are separate.
- Annual crop disappearance, spring sowings, spent fall growth, winter canes, bare deciduous crowns and persistent evergreens retain their existing contracts. The 1812 scene is 14 August, before the fort was burned; it must not inherit the 1871 city's fire.
- Fire arrival remains the mapped 1871 clock, including spared areas. Burned leaves stay absent through detail/season rebuilds; rewind/reset restores the proper live state. Empty low-plant layers are not evidence of unburned crop meshes in that scene.
- Rooted bases, soil, stakes and poles stay rigid. Flexible crop stems and leaves use a bounded reconstructed stiffness and the common traveling gust. Color, sun-shadow and point-shadow displacement must agree. Conservatory plants under glass remain sheltered from exterior wind/snow.
- Full retains close geometry and fine leaf movement. Balanced uses the existing reduced representations. Light disables extra fine flutter while retaining the shared coarse gust; existing distance/visibility and template/draw ceilings still bind. The packed crop-wind attribute adds 65,369 bytes to the template set: 3,514,560 before, 3,579,929 after, under the unchanged 3,600,000-byte ceiling; far triangles remain 192,060. No new quality UI or synthetic hardware label is introduced.

## Missing garden bounded by existing evidence

`data/enclosures/wabansia_doctors_garden.json` already encloses the doctor's garden in 1835, supported for its existence by `chicago_democrat_1833_1835`, claim c017 (16 July 1834). Its 13 by 17 metre interior, house/barn clearance and gate are already reconstructed. The missing crop planting is bounded to that enclosure and its existing ground treatment: four beds and 22 placements (seven potato, five cabbage, six carrot, two currant and two gooseberry). The resulting town has 90 gardens and 381 beds; the original 89 garden objects are preserved exactly. Every crop, bed arrangement, count and position is reconstructed under `L-wabansia-garden-3866`; the later printing `mmahon_1857_american_gardeners_calendar` is a period gardening proxy, not a contemporary report about this household. No house, fence or historical species attribution is changed.

## Remaining realism gaps

The complete inventory is broader than this first batch. 1871 parks currently have tree stems and colored ground rather than near grass/understory; Union Park's accepted vegetation note names a deciduous/evergreen mix, but generic context stems do not establish individually sourced evergreen species. There is no garden layer in the 1871 scene. The 1904 lawn polygons lack close grass blades. Baked architectural wall ivy, railway tufts and sheltered conservatory plants use separate geometry routes and need their own bounded treatment. The older separate wild tree-head route also needs its own species flowering/seed-head audit. Crop calendars remain representative seasonal recipes rather than continuous observed growth. Rain/wetness, drought, disease, snow loading and progressive individual fire damage have no general measured flora simulation.

Next appearance work includes less regular minor branching, better species-specific close bark and leaf forms, richer ground contact, more natural lighting and stable far representations. These are not solved by adding a citation, a new test or a higher graphics label. Placement evidence remains incomplete. New species occurrence, planting or historical condition must keep its source/grade, or be explicitly reconstructed.

## Qualification

The original complete Native gate must precede the manual commit, and the original published smoke must pass on desktop and phone before merge. Original performance, moving-frame and upload/release policies remain unchanged. Walking-height review uses actual four-season and quality states; burned/reset and evergreen behavior require their own checks. Source-labelled logs, images, matrix results and exact merge proof are retained in `kevinrhaas/chicago-evidence` under `evidence/living-flora-2026-11-29` and cited from the PR. Diagnostic screenshots do not measure physical-GPU frame time.
