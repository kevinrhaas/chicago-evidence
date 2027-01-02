# Inside Chicago’s 1871 landmarks

[PR #3574](https://github.com/kevinrhaas/chicago/pull/3574) · [T-4912](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4750-4999/T-4912-1871-interiors-bring-detailed-furniture-in-the-l.md) · [Tested source](https://github.com/kevinrhaas/chicago/tree/bfa7810602eff0c188a888499fb9cd9b300900e3/chicago/4d)

## Every planned room

The [room register](routes/room-views.csv) records one destination in each of 270 rooms across all fourteen authored landmarks. [Walks and returns](routes/) cover all 29 street doors and 29 stair flights with both the procedural and detailed layouts. All 596 round trips passed.

At each destination, we tested the detailed furniture in eight directions. Across 2,160 views, all 62,573 intersecting instances retained the original placement, tint and lit material. Another 291 instances fell within the conservative margin at the edge. No room draws were dropped. Second Presbyterian had the peak at 499,998 triangles. Tremont House had the most draws at 97. These are Node geometry checks against the Full limits, with GLB images suppressed.

## Turns, stairs and changes of camera

[Camera sweeps and replays](cameras/) exercise the hotels and Crosby’s. All 50,576 samples passed. A sampled view counts once per camera, stand and tier. The 25,288 Full samples reached 500,000 triangles and 92 draws. The same views on Balanced reached 300,000 and 93. Every detailed piece intersecting the view remained represented. Of the pieces within 2.5 m in the Full samples, 31,166 of 31,569 kept original geometry. That includes every one of the 22,875 near appearances at the hotels.

| Full sweep | Median selection time across grid samples | 95th percentile |
|---|---:|---:|
| Crosby’s Opera House | 0.244 ms | 12.62 ms |
| Sherman House | 0.115 ms | 10.15 ms |
| Palmer House | 0.087 ms | 2.04 ms |
| Tremont House | 0.031 ms | 1.53 ms |

These are wall-clock readings while Node and software rendering shared the machine. The variation includes scheduling. The measurements exclude GPU time. Pieces can switch levels together during a turn. The largest group in the Full sweep was 77 far pieces at Crosby’s. A count of changes alone cannot show how noticeable they are.

## Textures and silhouettes

The source furniture and its credits remain in the model kit. A reproducible file of 2,028,838 bytes references 268 reductions of 132 original models. The [chair study](chair/) compares the upholstery and carved back of the Meeks chair at 48 angles against the full model, including the first draft and the revised reduction. The coarsest version’s upper-back mismatch fell from 25.13% to 17.74%. This measures resemblance to the original model. Independent historical and visual review remains separate.
