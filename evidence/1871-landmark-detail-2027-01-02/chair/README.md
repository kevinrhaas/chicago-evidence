# Meeks side chair, Crosby’s Opera House

The first view from the central aisle showed angular patches of red cloth intruding on the dark crest of the farther chairs. This test isolates the chair. It compares each reduced version with the 15,758-triangle model in the museum collection kit. The reference is the original 3D model of Art Institute of Chicago object 1971.442. The test makes no claim about fidelity to the historical auditorium.

## Results

The percentages show how often a pixel differs from the original model. Each comparison uses the same 48 directions. Lower is better.

| Approximate target | Setting | Actual triangles | Wrong material | Silhouette mismatch | Combined mismatch | Upper back mismatch |
|---:|:---|---:|---:|---:|---:|---:|
| 4,500 | Shared | 4,468 | 5.14% | 1.46% | 6.60% | 7.58% |
| 1,450 | Initial | 1,426 | 10.50% | 4.45% | 14.95% | 14.15% |
| 1,450 | Revised | 1,438 | 9.71% | 4.44% | 14.16% | 13.78% |
| 815 | Initial settings applied to the new target | 814 | 14.07% | 8.16% | 22.23% | 19.87% |
| 815 | Revised | 814 | 12.02% | 7.45% | 19.46% | 16.35% |
| 360 | Initial | 338 | 15.28% | 17.03% | 32.30% | 25.13% |
| 360 | Revised | 326 | 11.92% | 15.04% | 26.96% | 17.74% |

The 815 target is new. It reduces the jump between the middle and far versions. The two intermediate versions use the meshoptimizer RegularizeLight flag. The far version raises the UV weights to 0.225. The most detailed reduction and the original chair stay unchanged.

## How to read the numbers

A CPU rasterizer projects the chair orthographically into a 192-pixel square representing 1.4 metres. It tests visible surfaces with a depth buffer, discards back faces and uses the existing texture’s alpha channel to identify upholstery or wood. Nearest-neighbour sampling keeps the comparison independent of browser filtering. The camera faces the chair back in 32 views, with eight yaw angles from −31.5° to 31.5° and four elevations from 3° to 27°. Sixteen further views cover its sides and front. Every angle and count is in [the raw measurement file](meeks-profile.json).

The denominator combines pixels covered by either model across all views. Wrong material counts pixels covered by both models where the fabric and wood labels disagree. Silhouette counts pixels of the reference missing from the reduction plus pixels added by the reduction. Combined mismatch counts either error once. The upper back column measures the combined error in the top 37% of the 32 rear views, using just the occupied area there. The raw file also includes mean absolute error in the red texture channel on overlapping pixels, before colour tinting.

These are single-chair measurements. Lighting, neighbouring chairs, perspective, antialiasing, mipmaps and the choice of level during a walk all affect how the room looks. Use the actual room captures for those judgments.

## Reproduce

Run from `chicago/4d` with the furniture GLBs and the first PR revision `e6a5dad303ff99198cd9b3bd5d7ddaa335a6f83b` available in Git. The script reads that revision’s builder and verifies its checksum, using its original projection code for both settings. It does not write into the checkout.

```sh
npm install --prefix /tmp/meeks --ignore-scripts meshoptimizer@1.2.0 sharp@0.35.5
node /path/to/meeks-profile.mjs --tools-root /tmp/meeks > /tmp/measurement.json
cmp /tmp/measurement.json /path/to/meeks-profile.json
```
