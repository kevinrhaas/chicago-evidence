# Chicago in October 1871 · Inside fourteen landmarks

[PR #3549](https://github.com/kevinrhaas/chicago/pull/3549) · [T-4895](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4750-4999/T-4895-1871-interiors-finish-the-material-pass-across-a.md) · [Reviewed revision](https://github.com/kevinrhaas/chicago/tree/68ef3873e835fed4a39e8406a4579c481ee52009/chicago/4d) · [Parent](https://github.com/kevinrhaas/chicago/tree/e1ea58e827de32de20655103dd8e2acb2c7970f9/chicago/4d)

Download the [comparison gallery](1871-landmarks.html) and the [route atlas](routes/1871-rooms.html) to open locally. The gallery has a split view, whole-frame toggles and a full-size view. The atlas follows any of 270 routes floor by floor, with furniture omitted from the diagram.

![Paired desktop views of the bank, pumping station, gallery and Court House](1871-landmarks.jpg)

[Checks on the merged code](merged/README.md) include four additional renders and 92 passing local tests. The auditorium and side-box desktop comparisons include an option to show the separate chair fitting that landed before the merge.

## How to read the evidence

**Thirty camera views in two profiles.** The [camera table](views.csv) links to 120 original PNGs, with separate records of lamp state, exposure, geometry and draws. Both sides use the same coordinates, time, sun strength, lamp state and measured exposure. The two Court House views gained four triangles each to close the underside of the cornice. The remaining 56 pairs kept the same triangle counts. The HTML uses high-quality WebP copies. For pixel comparisons, use the PNGs and [their hashes](photos.sha256). [Replay the renders](REPLAY.md).

- At the bank, look through the brass wicket. Check the edge of the marble. At Field, Leiter & Co., compare the weave around the rolls.
- In the Court House, look under the moulding and up at the shadows inside the dome. Compare wood and writing surfaces in the Chamber of Commerce.
- At the Water Works, check the timber around the cylinder. Look along the grain in the Galena elevator and O’Leary barn. Follow the pine trim around the doorway in the cottage.
- Compare the window colours in Second Presbyterian and St. Michael’s. Look at Crosby’s side box and the two tiers of pictures in Atkins’s gallery. The paintings, colours, boards, stone veins and glass profiles are reconstructions.
- Visit Palmer House, Sherman House and Tremont House. Look along the grain on the guest doors, then compare the nearest place glass from two angles at Sherman. The bowl still has faceted sides. The shader approximates transmission and does not trace the linen pattern.

**All 270 rooms.** The [route summary](routes/route-summary.json) covers 14 plans, 29 street doors, 29 flights and 858 risers. A 60 Hz simulation made 270 primary round trips, 28 from alternate entrances including the other bank door and 21 with alternate church fittings. All 319 passed, with every destination in the room culler’s visible set at both tested eye heights. Second Presbyterian has 13 rooms in this revision. The two O’Leary cottages share a plan with separate entrance networks. [Route method and reproduction](routes/ROUTE-CHECKS.md).

**Inspection.** The cottage regression tests the jamb, lintel, plaster, window, open doorway and moving leaves. At Palmer House, solid upper floors block inspection but an open stair well passes the ray. The 44 items repositioned by the gallery change remain pickable by their boxes. The [Crosby comparison](routes/gallery-changes.json) preserves all 1,122 records and 125 lamps. Authored plans and seating positions are unchanged. The picking tests leave detailed furniture silhouettes and multi-part plans without a shared room frame outside their scope.

## Performance and limits

| Sample | Highest draw count in the entry census | Highest frame triangle count |
|---|---:|---:|
| Phone, 390 × 780, procedural furniture | 60 | 145,340 |
| Desktop, 1280 × 800, generated furniture | 82 | 8,466,063 |

The [landmark walk](checks/landmark.log) samples more camera positions than the image gallery. Its Light peak is 60 draws and 149,958 triangles. The archived [local tests](checks/) include the landmark, surface, inspection, overlap and lighting suites. These are 90 distinct tests. Focused replays repeat some of them.

**Full desktop geometry is over budget.** In both revisions 18 of 30 desktop frames exceed 500,000 triangles. Additional instrumented renders isolated the landmark group at Sherman House and Crosby’s. The worst Crosby view submits 8,466,051 interior triangles, with only 12 more outside the group. See the [batch analysis and visibility estimate](desktop/README.md) and [performance ticket T-4912](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4750-4999/T-4912-1871-interiors-bring-detailed-furniture-in-the-l.md). A performance pass should preserve the near chairs and avoid missing rows or changes in silhouette.

These are local WebGL renders of selected views and a separate walking simulation. They do not establish photographic fidelity in every room, physical-device performance, public street entry, the effects of a live crowd or the quality of generated buildings. A further Lake Street review remains an owner decision.
