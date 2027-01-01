# T-4872 · Frances Glessner’s fitted hem

The same textured 1904 figure at LOD1 and the same idle pose appear in both views. The ten garment passes from the skirt test run before the shared model is cloned. With the legs held still, a constant acceleration of 1 m/s² isolates the swing of the hem against the thigh. The camera follows the figure from the side. Forwards is right.

The time base is 120 ticks per second. The first two steps each take one tick. The following steps alternate four ticks and one tick. Hold each PNG until the next sample. At ticks 41–42, the front moves forward by 10.42 mm before and 0.07 mm after. The largest absolute one-tick movement across ticks 31–62 was 10.42 mm before and 0.59 mm after.

Each entry in frames.json records the mean displacement along the figure's forward axis of the same 38 skinned vertices selected at rest. The vertices are within 40 mm of the bottom and 20 degrees of straight ahead. The field travel_mm measures displacement from rest. The field step_mm measures displacement since the previous frame. The silhouette check in verify.py measures pixels independently on 70 scanlines.

Run node hemshot/capture.mjs from the workspace containing capture/kit.mjs, base/ at the baseline chicago/4d tree, and hemfix/ at the revised chicago/4d tree. Use Python 3 with Pillow and NumPy to run hemshot/verify.py after rendering. This is an isolated WebGL contact study. It does not establish physical-device performance.
