# Regenerated actual-city turn proof

Fresh capture on 2026-11-30 from immutable PR source `76a1da9b48e199c65a2e3d8604a42e5b6b35a53d`, tree `a03a893cc01b21f60f2acc18dc32278c29d8d352`. Earlier lost screenshots, traces and hashes are not restored or claimed equivalent.

Capture: 2026-11-30T23:29:07.298Z to 2026-11-30T23:38:30.291Z. All six new PNGs were viewed after capture; see `visual-inspection.json`. The single browser and server closed cleanly and the server port refused connections.

| Profile | Trace | Body turn | Planted shoe turn | Ball drift | Sampled skinned sole drift |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full 1280x800 / LOD0 | 180 | 5.625 deg | 6.546e-09 deg | 1.206 mm | 1.312 mm (45 points) |
| Light 390x780 / LOD2 | 180 | 5.625 deg | 5.275e-09 deg | 1.206 mm | 1.252 mm (71 points) |

The native John asset `glessner_john_j_1904` and shipping idle/walk clips run in the actual published 1904 city. No actor or gait module was substituted. The daily routine and world clock are held; the native human layer advances at 1/30 s for six simulated seconds per tier (360 samples total). The selected left-foot contact pair is at 1.4 and 1.5 seconds. Every recorded value is finite, timestamps have 30 Hz spacing, all six bounds checks pass, and both traces end standing with idle gait and zero gait weight. Light expression allocation remains zero heads and zero bytes.

Route: a 17-point quarter-circle court arc, `t=i*pi/32`, `i=0..16`, `E=1357+2.5*sin(t)`, `N=-3234.2-2.5*(1-cos(t))`; end `(1359.5,-3236.7)`. Native camera eye `(E1362.5,N-3238)`, world height `6.015000038 m`, vertical FOV 62 deg. Aim tracks John between contact pairs and stays fixed within the measured pair. The real SkinnedMesh matrix update refreshes bind matrices before sole sampling.

Evidence is limited to this final-source diagnostic path. The Light phone-sized viewport uses the desktop context; fresh touch-phone default-Light evidence belongs to the separate expression packet. SwiftShader timings are not hardware performance measurements.

The 55 source/published module hashes match before and after; 53 served runtime module hashes and three served John LOD asset hashes are recorded in `manifest.json`. Source and mirror stayed frozen. Default checkout remained `c0d4f425ae2ba59e653e8afc0cdad6a7aa0b288a`; no tracked source, index, refs, publishing output or GitHub state was changed by this capture.

No page, WebGL, local HTTP or human-asset failure was recorded. The raw known localhost narration-index CORS failure is retained and classified separately. Two earlier short-ready-budget attempts produced no images or trace and remain preserved in `failed-attempt-1` and `failed-attempt-2`; they establish no movement regression.

Verify the new packet with `sha256sum -c SHA256SUMS` from this folder. `city-turn.json` contains the complete 360-sample trace; `capture.cjs` and `turn-core.cjs` contain the reproducible capture setup.
