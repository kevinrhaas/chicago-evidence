# Union Stock Yards, July 1, 1893

## Finding

Model the eastern stone gate across Exchange Avenue at the Peoria alignment, with the police rooms still attached at its south end. A visitor approaching west from Halsted sees the steer head and the police rooms on their left. The [Chicago Tribune, August 15, 1879, transcribed by Chicagology](https://chicagology.com/prefire/prefire084/) reports the just-completed $15,000 stone entrance, machinery lifting the central iron gate and rooms for the yard police on the south side. [Rand McNally, 1893, p. 170](https://archive.org/details/randmcnallycosbi00lawr/page/n181/mode/1up) independently places the watchman by the small building on the visitor’s left. The National Park Service nomination describes the **architectural attribution to Burnham and Root as probable**. The City landmark inventory lists 1875. The contemporary completion notice and the nomination support 1879 for this gate. The carved date 1865 refers to the charter.

No duplicate surfaced in the 1893 data or renderer. The similarly named `renderers/web/js/stock-yards-1893.js` supplies stalls and service sheds on the fairgrounds, as documented in `docs/RESEARCH/worlds-fairs/1893/STOCK-YARDS.md`. The Union Stock Yards mention in `data/context/1893_downtown.json` is a John Sherman house note. The gate is outside both main heightfields and both local additions. Jackson Park starts at E 2470, downtown at E 650 and N −4148, the Englewood extension at E −360 near 63rd and Wallace, and the La Salle extension at E 350. A distinct local patch with its own destination is appropriate. Do not attach this to the fair’s livestock pens.

## Registration

Use project metres in `data/datum.json`. Transform longitude, latitude to EPSG 26916 and subtract 447072.7 E and 4637395.8 N. The renderer uses X = E, Z = −N. The gate survives on its original site per [NPS, Old Stone Gate, NRIS 72000451, section 7](https://npgallery.nps.gov/NRHP/GetAsset/NHLS/72000451_text). The 1971 repairs changed the edges and setting.

| Control | Project E, N in m | Use |
|---|---|---|
| [City building footprint 429796](https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=429796), AERIALS98 | −933.852, −7556.480 | Preferred estimated center of the surviving stonework. Converted center 41.8186014 N, 87.6485184 W. |
| Simplified east wall, south to north | −932.411, −7561.835 to −932.246, −7551.173 | Long axis points 0.889° east of grid north. East-face normal has grid bearing 90.889°. |
| [City landmark L-201](https://data.cityofchicago.org/resource/uct4-hrvh.json?id=L-201) | −947.310, −7553.343 | Centroid of the modern protected parkways. About 14 m from the gate. Unsuitable as the arch center. |
| Halsted at Exchange | about −707, −7560 | Neighborhood orientation check. Modern west frontage at 4150 S Halsted is E −719.2, facing the east frontage around E −695. The nominal road center is an estimate. |

The isolated 1998 footprint within the protected gate plaza is a 35 × 10 ft rectangle, with neither an address nor a building name in the GIS attributes. Its location agrees with the surviving gate, but its width truncates the wings. Use its position and orientation with a few metres of allowance and verify with another survey before treating as exact. Use the NPS widths below for the geometry. The City GIS is a present-day control only. The locally bundled modern street clip ends at N −7100 and does not reach this site.

For a local model define u positive east along Exchange and v positive north along the gate. Convert to project coordinates with

```text
E = −933.852 + .999880 u + .015516 v
N = −7556.480 − .015516 u + .999880 v
```

Start with an unoccluded inspection view about 24 m east, looking west, and a second southeast view from u=17, v=−11 to include the police rooms. These are proposed views. No exact historic focal length or eye point has been recovered. No 1893 vertical control was located. The building footprint layer reports zero stories and supplies no useful elevation.

## Map controls and route

- [Rand McNally, Standard Map of Chicago, 1892, SE sheet, University of Chicago](https://www.lib.uchicago.edu/e/collections/maps/chi1890/G4104-C6-1892-R3-SE.html). The source raster is 9528 × 15716. Read full-resolution Zoomify level 6, tiles x 3–6, y 1–3, with origin at the upper left of the full image. Exchange runs east–west about row 535. Halsted crosses at column 1469. The map explicitly labels Transit House south of Exchange by Halsted, Town Hall near Root, tracks running N–S across Exchange, the Exchange Building south of the avenue inside the yards, and Water Works north of the avenue. The 1879 gate itself is too small to resolve confidently. The State and Halsted axes are about 1,196 pixels apart. One mile gives about 1.35 m/px horizontally. The GIS gate projects to roughly column 1300 near the rail group, so the exact separation between the tracks and stonework needs a larger-scale survey. Do not run rails through the arch on this reading.
- [Rand McNally’s 1893 guide, printed plan p. 169](https://archive.org/download/randmcnallycosbi00lawr/page/n180_w1600.jpg) and [text p. 170](https://archive.org/details/randmcnallycosbi00lawr/page/n181/mode/1up). For a first patch cover Exchange from Halsted to the west side of the Exchange Building, about u=+255 to −350, v=−170 to +195. The plan identifies the Exchange, Water Works, private streets, yards and rail approaches. The key symbols are generalized. Between Halsted and the gate include the Transit House approach and a ground-level railway reservation. West of the gate, provide a clear westward public walk past fenced stock pens to the brick Exchange Building, with the tower beyond to the north. The guide says visitors could take the 39th Street horse-car to near the entrance at Exchange and Dexter Park avenues. Dexter Park is a period route reference. Do not substitute a modern street label in the 1893 visitor text. The 1892 Exchange Pavilion at the horse and mule market was 185 × 530 ft (56.39 × 161.54 m). The guide places the market two blocks south. Its exact corners are unresolved.
- [Rascher, bird’s-eye view of packing houses and yards, reproduced as 1890](https://chicagology.com/wp-content/themes/revolution-20/chicagoimages5/1890MeatpackersMap.jpg). Read the upper-right quadrant for Transit House, the railway fan, timber pens and covered walkways. This is a perspective image. Use the 1892 plan for alignment. The local street and yard colors, individual pen sizes and track counts remain estimates.

## Geometry and photographs

[National Register nomination, section 7 continuation pp. 1–2](https://npgallery.nps.gov/NRHP/GetAsset/NHLS/72000451_text) gives the following. South is on the viewer’s left facing west. The two side entrances have different widths.

| Component | Reported dimensions | Metres |
|---|---|---|
| Gate including both wings | roughly 50 ft wide | 15.24 |
| Central roof height | almost 32 ft | about 9.75 |
| Central opening | just under 16 ft wide, 17 ft clear height | about 4.88 × 5.18 |
| South pedestrian opening | 6 ft | 1.83 |
| North pedestrian opening | 7½ ft | 2.29 |
| Wing heights | described as about half the center | use photographs for actual roof and eave proportions |

- [Historical east elevation reproduced by Chicagology](https://chicagology.com/wp-content/themes/revolution-20/chicagoimages/unionstockgate.jpg), 1906 × 735 pixels, **date unverified**. It shows attached southern police rooms, a hipped sheet-metal roof, chimney, dormer, stepped connection to the south passage and a raised central grille. Retain the side gate leaves as hinged ironwork. Reconstruct the turrets and high gable finials visible in this view. The long lintel lettering appears to read “UNION STOCK YARD – CHARTERED 1865”. Trace the separations from the stone blocks in the detail photograph rather than adding a freestanding sign. This view does not establish the exact July date of the overhead passage, pole or lamp. Its placement beside a 1879 newspaper account is not a photograph date.
- [Ralph J. Christian, NPS photo set, November 1977](https://npgallery.nps.gov/NRHP/GetAsset/NHLS/72000451_photos), photographs 1, 2, 4 and 5. No. 1 faces west from the east, no. 2 resolves carving and voussoirs, no. 4 shows the southeast return and no. 5 the northwest. Use rough-faced Lemont limestone, dressed arch surrounds, two false triangular gables and the projecting carved steer head on the **east** gable. The historic attribution of the steer to “Sherman” is a tradition. The main arch is shallow and segmental. The original iron grille lifts into a slot under the arch. Photograph 1 has the central opening between about x394 and 614 on a 950-pixel-wide preview, with the whole stonework around x184–830. This gives an overall width near 47 ft if calibrated on the 16 ft opening, which corroborates the approximate 50 ft NPS dimension more closely than the GIS rectangle. Check perspective before fitting.
- [Carol M. Highsmith, Library of Congress](https://www.loc.gov/pictures/item/2011630451/) is explicitly dated between 1980 and 2006. Use only to cross-check surviving material. Rights and publication provenance for any image file must be checked separately before incorporating it into the app.

Exclude the later fire memorial, present splayed traffic island, replica lamps, relocated pen paving, planted plaza, restored rough south wall and oxidized copper replacement roof from the 1893 reconstruction. The stone police quarters were demolished in November 1971. Their masonry was reused for repairs. The same restoration removed a northern gatehouse. Its age and presence in 1893 are unproven. The surviving southern iron gate alone does not establish that the northern pedestrian leaf was absent in 1893. Do not model a later elevated passenger station on the basis of the 1893 guide’s transfer at 39th Street.

## Outstanding evidence

The gate and its orientation are well constrained. A larger-scale cadastral or fire-insurance sheet at Exchange is still needed to resolve the police rooms’ plan, rail alignments and precise Transit House and Exchange setbacks. The undated elevation and the post-restoration photographs do not substantiate a perfect 1893 photo match. Keep those gaps explicit. The source review and notes add no geometry or tickets.
