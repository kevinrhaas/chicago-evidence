# T-4303 · H17 · Hair when two people trade the last detail slot

This folder is an independent CPU experiment on merged code. It changes no checkout files. The baseline enables the incoming layer and disables the outgoing layer completely in one update. This also zeros the previous tip displacement. The proposed patch retains the incumbent while its density falls, assigns the freed slot, and raises the incoming density. Each strand card has a fixed seed. The proposed shader uses that seed to stagger the cutoff with a shared density control. The spring returns toward rest while parked. Base caps, pedestrian visibility, triangle limits and head limits stay in place.

## Reproduce

Start from a populated Chicago checkout at `04a82cd103b2cc5de632574bfe843a71bbc61f70`. The two hair modules and the tested exports are identical on merged dev `152238c9521877672e541d1c75d176178ef6f38a`. These measurements used Node v22.24.0. Use a shell with Git and Node on the path.

From `chicago/4d`, run the following with the location of this H17 folder. Keep all six supporting files beside the README.

```sh
sh path/to/H17/run.sh
```

The runner copies two source files to a fresh temporary folder, applies `prototype.patch` only there, runs both versions, then removes those copies. The candidate uses a Node loader hook. `results.log` has the measured outputs. No browser, server, audio, external service or GPU is required.

## Observations

At Full, 17 synthetic heads compete for 16 active slots. The last incumbent moves at 1.4 m/s. Its challenger approaches 0.4 m closer, crossing the 0.35 m preference for the incumbent. Each layer costs 9,000 triangles. Both versions draw 16 layers and 144,000 triangles throughout. The baseline changes the density control by 1 in one frame, with tip displacement dropping from 1.97 mm to zero. The candidate keeps that offset on the next frame to within 0.001 mm. These offsets measure tip motion. Root drift still needs separate verification.

| Simulated Hz | Largest candidate density step | Time until incoming layer is full |
| ---: | ---: | ---: |
| 30 | 0.2500 | 233 ms |
| 60 | 0.1250 | 250 ms |
| 120 | 0.0625 | 258 ms |

- `replay.mjs` also checks the Balanced triangle cap with nine actors and eight active slots, and the Full triangle cap with ten actors and nine active slots. A held frame, mid-transfer reversal, switch to Light, turns and gusts are covered. At all three rates the tied tip stays within 2 mm and the loose tip within 5.94 mm in the gust exercise.
- `cards.mjs` generates actual scalp or facial cards over the bare John and Frances Glessner exports at LOD0 and LOD1. It follows their material uniforms and reads the generated card seeds. With unit input coverage and a 0.5 alpha cutoff the largest estimated single-step loss at 120 Hz falls from 100% of a layer to 8.84%. This estimates per-card cutoff from the shader math. It does not count rendered pixels or reproduce the final photographic variations.
- The original `tools/test_human_hair_dynamics.mjs`, `test_human_hair.mjs` and `test_human_scalp_coverage.mjs` passed with the candidate loaded.

## Limits and dependencies

This addresses competition for a slot within one detail tier. It deliberately defers incoming detail until the old layer can release its budget. A fast approach could expose that delay. Range exits, hiding indoors, removal and tier changes can still cut immediately. Priority remains distance-based. The shader has passed CPU assembly checks only.

Keep T-4303 open. Check T-4302 (H16 groom and facial hair) and T-4291 (H05 desktop budget settings) before integration. Measure projected coverage, root movement relative to the scalp within 2 mm, hat, ear and collar clearance, actual transitions and pauses in motion. Compare matched views with and without multisampling on target GPUs. Check costs, lower tiers and the full gate before proposing a merge.
