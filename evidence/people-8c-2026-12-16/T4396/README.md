# T-4396 · Dressed hand release

John’s two rows of drawn teeth share the skin material with the body. The body supplied 14,517 vertices at the nearest level. When the 36-vertex tooth mesh came last, it displaced that count. Both little finger roots moved outward 6.21 mm. The correction chooses the body surface regardless of mesh order. On longer hands it moves part of the bend from the middle joint to the knuckle, keeping the direction of the tip and easing the backward lift at the base.

The matched Metal stage shows 6327117122 before and with the T-4396 action module. Its SHA-256 after combining the two changes is 567cd69d62d19f6495a0e6abec3f3b9e31ae37ecb089d17f3691aee199f457db. The six identities are John and Frances Glessner, Mary Reynolds, Patrick Mahoney, Charles Lee and Isabella Cooper. The 300 pairs match on camera, subject, asset, time, pose, face and Chromium version. We verified all 600 PNG hashes. The three instants shown are clasp, 133 ms and 300 ms. Each saved frame spans four simulation steps at 120 Hz. The outer silhouette can still show an angle where the finger joins the palm.

![Release at 161 degrees](hands.png)
![Release at 200 degrees](hands200.png)

## Geometry

The [CPU results](geometry.json) include earlier experiments and the final fitted variant. On John, the closest measured gap near the little finger’s second joint at level 0 fell from 4.215 mm to 1.159 mm. All 1,820 samples across 35 fitted figures and four detail levels cleared the five tested finger pairs per hand. All 420 tested clasps cleared with a maximum gap of 11.28 mm. The tests sample selected triangles and poses. They cannot establish universal clearance. The hands-on-objects work remains separate.

Run the regression cases from chicago/4d with node tools/test_human_skin.mjs and node tools/test_human_actions.mjs. The former checks that the actual dressed model produces the same two little finger roots with drawn teeth first, last and removed. The latter checks posed skin during release and the secondary detail clasp on Otis and the 1812 country woman.
