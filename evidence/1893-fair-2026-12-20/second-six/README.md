# Jackson Park and the Midway · July 1, 1893

[Walk results](#seventeen-walks) · [Wooded Island](#wooded-island) · [Prior survey](../first-six/routes.md)

On [the starting build](https://github.com/kevinrhaas/chicago/commit/cebc5c57e89f36e682440e4f66cf46263af79c83), 466 of 483 mapped lines could be walked in both directions. The new build clears all 483 in both Full and Light. Gate lanes stay narrow, bridges retain their rails, and a walk to the service fence ends on the fair side.

| Work | Field notes | Plan |
|---|---|---|
| [T-4491](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4491-1893-midway-walkways-at-cottage-grove-the-viaduc.md) | [Midway gates](https://github.com/kevinrhaas/chicago/blob/dev/chicago/4d/docs/RESEARCH/worlds-fairs/1893/MIDWAY-GATE-WALKS.md) | [Open diagram](plans/midway-gates.png) |
| [T-4492](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4492-1893-stony-island-north-entrance-and-northern-pi.md) | [Cornell Avenue and northern pier](https://github.com/kevinrhaas/chicago/blob/dev/chicago/4d/docs/RESEARCH/worlds-fairs/1893/NORTH-GATE-WALKS.md) | [Open diagram](plans/north-walks.png) |
| [T-4493](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4493-1893-intramural-62nd-street-second-platform-and-.md) | [62nd Street station](https://github.com/kevinrhaas/chicago/blob/dev/chicago/4d/docs/RESEARCH/worlds-fairs/1893/SIXTY-SECOND.md) | [Open diagram](plans/62nd.png) |
| [T-4494](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4494-1893-south-inlet-bank-walks-at-implements-and-la.md) | [South Inlet banks](https://github.com/kevinrhaas/chicago/blob/dev/chicago/4d/docs/RESEARCH/worlds-fairs/1893/SOUTH-INLET-WALKS.md) | [Open diagram](plans/inlet-plan-section.png) |
| [T-4495](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4495-1893-five-constrained-walks-past-the-casino-krup.md) | [Casino and exhibit stops](https://github.com/kevinrhaas/chicago/blob/dev/chicago/4d/docs/RESEARCH/worlds-fairs/1893/FIVE-WALKS.md) | [Open diagram](plans/five-walks.png) |
| [T-4496](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4496-1893-wooded-island-sightlines-at-h-den-and-horti.md) | [Wooded Island](https://github.com/kevinrhaas/chicago/blob/dev/chicago/4d/docs/RESEARCH/worlds-fairs/1893/ISLAND-SIGHTLINES.md) | [Open diagram](plans/wooded-island-plan.png) |

## Seventeen walks

The walker follows each mapped line and its reverse from ground level, with the actual terrain, collision surfaces and bridge decks. A stall, a wet step, entering flight or an abrupt height change fails the run. The test separately checks 62 wall and landing positions. Polygons describe paved areas and have no single direction to follow.

[Starting run](checks/baseline.json) · [Walk repairs alone](checks/walks.json) · [Walks and planting together](checks/combined.json)

| Area and row | Walk | First stop outbound (E, N) | First stop returning (E, N) | Full and Light now |
|---|---|---:|---:|---|
| [Midway 1](plans/midway-gates.png) | Cottage Grove entrance to the Midway | 2571.71, -11108.59 | 2572.69, -11106.00 | Both ways |
| [Midway 36](plans/midway-gates.png) | East viaduct alignment | 3769.47, -11012.00 | 3775.88, -11190.84 | Both ways |
| [Midway 47](plans/midway-gates.png) | South entrance passage at Irish Industries | 4067.13, -11187.11 | 4067.17, -11186.11 | Both ways |
| [Midway 53](plans/midway-gates.png) | South entrance by the bonded warehouse | 4204.70, -12618.02 | 4207.14, -12618.44 | Both ways |
| [North 1](plans/north-walks.png) | Stony Island gate walk | 4191.72, -10588.54 | 4190.95, -10700.14 | Both ways |
| [North 2](plans/north-walks.png) | North entrance | 4190.73, -10405.19 | 4191.73, -10405.19 | Both ways |
| [North 63](plans/north-walks.png) | Northern pier entrance | 4570.15, -10401.80 | 4569.95, -10401.80 | Both ways |
| [North 240](plans/62nd.png) | Sixty-second Street approach | 4197.53, -11544.61 | 4198.67, -11552.08 | Both ways |
| [North 241](plans/62nd.png) | Service quarter link | 4195.40, -11423.09 | 4196.40, -11423.08 | Both ways |
| [North 325](plans/62nd.png) | Intramural 62nd Street station stair path, second platform | 4196.31, -11483.09 | 4197.31, -11483.11 | Both ways |
| [Honor 44](plans/inlet-plan-section.png) | Implements and South Pond | 5251.02, -12064.98 | 5248.06, -12057.67 | Both ways |
| [Honor 90](plans/inlet-plan-section.png) | La Rábida inlet bank | 5279.82, -12056.92 | 5281.65, -12055.31 | Both ways |
| [Honor 52](plans/five-walks.png) | Casino south terrace | 5249.76, -11946.32 | 5252.29, -11946.41 | Both ways |
| [Honor 78](plans/five-walks.png) | Leather north crossing | 5417.14, -12134.90 | 5417.14, -12134.90 | Both ways |
| [North 15](plans/five-walks.png) | States at the northwest bend | 4274.12, -10524.73 | 4274.07, -10524.85 | Both ways |
| [North 80](plans/five-walks.png) | Great Britain walk | 4992.64, -10945.00 | 4992.64, -10945.00 | Both ways |
| [Midway 148](plans/five-walks.png) | 67th Street service walk | 5456.26, -12594.59 | 5456.26, -12594.59 | Both ways |

Coordinates are local metres from the starting Full run. A row is its location in the district's source file. Cornell checks start inside the public threshold because the booths are beyond the north terrain boundary. The northern pier test covers its land approach. The track shift, gate hardware and dry detour beside the pond are reconstruction choices. The 67th Street service walk does not establish public access.

[![How the bridge rails and the two bank paths meet](plans/inlet-plan-section.png)](plans/inlet-plan-section.png)

## Wooded Island

Six trees on the west walk and three beside Hō-ō-den frame the views. The island keeps its broadleaf count. The new low border at the veranda includes six shrubs, three seats and two hanging barriers. The sightline check tests 26 rays from five viewpoints. Planting clearances cover 25 walks, five landing areas and four bridge spans.

[![Tree placement and view corridors](plans/wooded-island-plan.png)](plans/wooded-island-plan.png)

### Period photographs

Arnold and Higinbotham, [*Official Views of the World's Columbian Exposition*](https://www.gutenberg.org/files/22847/22847-h/22847-h.htm), 1893. Open each plate for the original scan. The photographs guide the height of the banks, the breaks in foliage, and the arrangement of the Japanese garden. Neither the exact camera positions nor individual July planting locations are known.

| Horticulture across the water · 43 | Government Building and lagoon · 54 |
|---|---|
| [![Horticulture across the water](plates/043-sm.jpg)](https://www.gutenberg.org/files/22847/22847-h/images/043.jpg) | [![Lagoon tree line](plates/054-sm.jpg)](https://www.gutenberg.org/files/22847/22847-h/images/054.jpg) |
| **Japanese garden · 55** | **Shoreline and Horticulture · 57** |
| [![Japanese garden](plates/055-sm.jpg)](https://www.gutenberg.org/files/22847/22847-h/images/055.jpg) | [![Island shore](plates/057-sm.jpg)](https://www.gutenberg.org/files/22847/22847-h/images/057.jpg) |
