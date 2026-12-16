# T-4393 · Visual checks for the people queue

The [six-role findings](review/roles.md) link 27 matched pairs from the 467-pair Metal run. Before is 04a82cd103, after is 6327117122. These are chosen examples of surviving problems as well as the effects of the change. See the [earlier H02 review](../People-Mac/Visual-review.md) for the original list.

Two agents independently inspected [eight paired clips](../T4393-Metal-comparison/examples) for H28. [Review A](review/expressions.md) numbers frames from one. [Review B](review/stride.md) numbers them from zero and compensates for the motion of the floor grid. Both report improved toe clearance in the seven visible pairs, particularly C0805. Mary’s skirt obscures both shoes in C1333. The clips leave the precise contact point uncertain. Use the [measured intervals](../T4393-Metal-comparison) to select additional angles, especially where a moving shoe appears to skim the floor.

These are agent observations. Human assessment of natural motion and comparison with licensed movement references are outstanding.

## 120 Hz and cold entry

The [continuity results](transitions.json) compare ac/next-live on 04a82cd103 and ac/final-live on 6327117122. A fixed 120 Hz M5 Max display on AC power ran the isolated Metal crossing probe. All 320 transitions passed on both builds. The revised mean callback rate was 116.64 Hz with a 10.2 ms p95 and a 100 ms maximum. Both had one interval above 50 ms. The separate capacity test completed 48 exchanges. The 416-frame walking course returned no continuity flags and the lowest sampled shoe improved from −14.68 mm to −1.72 mm.

The [cold entries](cold-starts.csv) use four matched trials per route and build. Stock is 04a82cd103. Candidate is 6327117122. The 15-second full-town entry windows began on arrival. We alternated test order, stopped the Linux VM and ran no other test suite during the trials. Other system workloads could still vary. Both builds kept peaks of 1,560 on Lake and at the fire and 171 on Prairie. The revised and earlier builds delivered 90 of 90 and 93 of 93 worker requests respectively.

Median time until the crowd was ready changed from 1,305 to 1,276 ms at Lake, 1,930 to 1,881 ms at the fire and 2,082 to 2,104 ms on Prairie. The closest full-detail arrival on Lake moved from 5.12 to 5.28 seconds. The largest single interval in the candidate run reached 243.3 ms at the fire. These runs measure submissions and readiness, leaving the H01 presentation and H40 stall checks open.
