# T-3866 review plan

Prepared from primary Dev checkout `465e548de4b47658b88e563a9ebed78e27b690a9`. No application source, index, refs, tickets, old evidence, browser state or published bytes changed by this audit. The external harness is `/workspace/work/living-flora-review.mjs`; syntax checked with Node22. **It has not run against a browser.** Parent must supply final source pins and publication readiness first.

## Source and execution

The harness requires explicit `--head` and `--tree`, verifies HEAD, unstaged tracked content and exact index-to-tree equality, binds every published walk JS module (except the publisher's intentional changelog shim) byte-for-byte to source, and binds relevant garden, street tree, yard, scene and fire JSON semantically. Hashes of both source and published bytes are guarded before settings, after images and at completion. The same guard supports an explicitly labelled staged precommit tree or a committed feature head. It never publishes and never substitutes source files in the app server.

Example, **only after parent authorizes browser execution and provides those actual pins**:

```sh
env -u GH_TOKEN -u GITHUB_TOKEN -u CHICAGO_TICKETS_DIR \
  PATH=/workspace/work/node22/bin:$PATH \
  NODE_PATH=/workspace/work/node22/lib/node_modules \
  node /workspace/work/living-flora-review.mjs \
    --repo /workspace/work/living-flora --site /tmp/living-flora-published \
    --head ACTUAL_HEAD --tree ACTUAL_STAGED_OR_COMMITTED_TREE \
    --year 1835 --viewport desktop --out /workspace/work/living-flora-visuals/1835-desktop
```

Run each year and each viewport separately. Default exercise: four seasons × Full/Balanced/Light, with screenshots for Full's four seasons and summer at Balanced and Light, so settings can be compared at the same season/camera. Optional `--tiers`, `--seasons`, `--stands` and `--capture` split work to fit a bounded foreground invocation; a partial invocation does not certify omitted combinations. `--fire off` or `--motion off` can keep selected pieces in separate source-bound calls. Preserve incomplete/negative reports and use a fresh output path on any retry.

The app uses actual settings and actual published geometry. Raster draws are temporarily held during rebuild/position changes exactly as existing `qa_vegetation_t3747.mjs` does; the real renderer draws every captured frame. Frame pacing is set to Fixed for stable stills. No original smoke, Native or performance threshold is changed. The harness reports no FPS or hardware performance claim. Parent retains the original smoke at both viewports and original applicable timing policies separately.

## Coverage and limits

| Scene | Cameras and behavior | What the pictures can establish |
|---|---|---|
| 1812 | Commanding-officer garden at walking height; an actual riverbank vine if found by observing the existing tree build | Corn/vegetable/cane appearance and seasonal ground, then a real grape/creeper curtain with its woody support. The first fort remains the August14 scene; no1871fire state is applied. |
| 1835 | Inside the doctor's accepted Wabansia enclosure, looking across crops from the existing gate path; actual planned riverbank vine | The omitted bounded garden now planted, seasonal crop character and its ground, natural vine leaf loss. This is not a town-wide historical placement audit. |
| 1904 | Existing backyard-crop stand from `qa_vegetation_t3747`; actual Prairie1808 arborvitae at E1390.18,N−3247.09 | Crop rows moving/seasoning and a specifically identified evergreen retaining winter foliage. A deciduous WaterTower view does not establish evergreen correctness. |
| 1871 | WaterTower placement/clearance view plus CourtHouse square tree view; mapped fire at Tuesday08:30, rewind to Sunday20:50, reset to null | Existing street/context tree coverage, bare and charred aftermath, rewind/reset. Burn stills deliberately hold the same daylight and summer viewing season so the comparison shows burn state rather than night lighting; report says so. No new1871gardens are implied. |

The vine probe is external observation only: it wraps the existing cached `TreeInstances.prototype.build`, records the real `vine_drape` stem positions and calls the original unchanged with `.apply`. The wrapper is restored at the end. No diagnostic plant is inserted and no product-only field added. If no vine exists in that scene's current plan, its camera is omitted and the report must not claim a vine picture.

Two diagnostic wind stills hold non-plant animation, set the shared gust clock to0and5.5s and advance the existing woody layer clocks. They render real color and shadow shaders. A person must view them; differing JPEG hashes alone are not called convincing motion. Shape-specific anchoring and color/depth/distance identity belong to the agent's focused runtime checks and the unchanged original policies.

**Sheltered plants:** Conservatory palms/bench plants and tubbed plants put under glass are separate baked/sheltered routes. Exterior wind, snow and burned state must not be blanket-applied to them. Front-yard seasonal recipes already remove summer tubs after frost and restore them in summer. These are audited as exclusions; they are not certified by an exterior evergreen view.

**Weather:** Current app has season/sun choices, ecological wet habitats and mapped1871fire. There is no general rain/storm/drought UI or historical weather record claimed here. Snow is a winter viewing reconstruction; this harness does not certify physical snow loading, rain wetness or storm damage.

## Existing focused checks to keep unchanged

- `node tools/test_1871_tree_handoff.mjs`: actual context and TreeInstances, current3543context/6693street records, preserved relocated IDs and removed pumping proxy, inspectable identity, Full/Light relief changes, bare fire leaves with retained wood, season/detail pending-build races, clearing/reset regrowth, zero-area winter leaf placeholders.
- `node tools/test_tree_motion.mjs`: real non-fading tier hysteresis; shared color/sun/point-shadow deformation and Light flutter uniform. New compass-direction behavior needs the wind agent's added focused check too.
- `node tools/test_tree_phenology.mjs`: dated species/variant leaf-out/shedding, stable surviving sprays and supporting wood, evergreen crown, spring bloom policy; form agent extends for vines and nativeJulydecoration.
- `node tools/test_vegetation_seasons.mjs`: all four supported years retain own target/representative seasonal dates; actual juniper/pine geometry uses evergreen atlas region; spring uniform.
- `node tools/test_gardens.mjs` and `node tools/test_back_yards.mjs`: existing seasonal crop plans, geometry/template byte/triangle/draw ceilings, picking/ground and yard recipe contracts.
- `node tools/test_fire_clock.mjs` and `node tools/test_fire_scenes.mjs`: actual fire/jaunt data, scene/time map and reader controls; these complement visible tree-state verification.
- `node tools/check_detail_ladder.mjs`: actual main source declares a decreasing quality ladder and defends ceilings. This is structural, not a replacement for measured original stock/moving policies.

The original full Native includes these and must complete before a manual app commit. Original published smoke at desktop1280×800 and phone390×780 remains the release gate; the external review is supplemental evidence.

## Static audit and preliminary diagnostic revisions

The exact initial helper/audit are preserved in `living-flora-review-revisions/r1-pre-static-audit/`. The R2 helper actually used for the earlier-candidate diagnostic is preserved in `r2-preliminary-tested/`, with its source hash and invocation pointer. Current R3 is syntax checked; no R3 browser has launched.

The single authorized earlier-candidate1835desktopFullsummer doctor view finished in106.53s. It produced one JPG, actually opened and reviewed, with the proper1835-07-01date and90gardens/381beds/5679plants, including22near plants in the doctor's four soil strips. It returned negative because the interrupted primary mirror lacked the normal prebuilt index; it is never final qualification. Its log, HTTP/cancellation observations, report, invocation, post-exit source guard and manual visual review remain at `living-flora-preliminary-doctor-review/`. The parent confirmed the interrupted Native publisher explains the incomplete mirror. No second preliminary browser ran.

Current safeguards and corrections:

- An absent `data/prebuilt/index.json` now refuses before launching any browser. Generated prebuilt metadata and build stamp are hash-guarded in addition to source-bound code/data. Parent will provide an independent frozen publication made only after the publisher finishes; Native's mutable publication is never reviewed concurrently.
- Original `pictureRefusalProbe` and `settlePictureWork` are extracted verbatim from the source's original smoke, including the60000ms cap/3000ms quiet interval. Missing local HTTP assets and non-cancellation failures still fail. Exact`net::ERR_ABORTED` events are retained separately, not re-labelled as missing assets: original`trackPictureFiles` removes both finished and failed requests from its in-flight set without treating transport cancellation alone as a missing picture. Zero page/shader/picture errors and a successful original quiet drain remain required. KTX2 state/fallback failures are also recorded in each view. R2's raw negative evidence is unchanged.
- Doctor camera now stands on clear garden ground south-west of the actual crop strips and aims at their center. The actual captured image verifies the framing. The1904backyard stand faces Calumet1830's carrot/lettuce/pole-bean rows at E1463..1467,N−3290..−3294; the evergreen stand faces the actual Prairie1808 arborvitae.
- Front-yard LOD dissolves explicitly settle before the still. For observed natural vines, the original returned timber rig is recorded and its existing`settle()`called for the still, avoiding an image of an unfinished LOD dissolve.
- The app's first seasonal material rekey intentionally runs in the background. The helper observes its original promise and awaits completion before rendering; it preserves and returns the original promise, then restores the method during cleanup. Geometry, uniforms and patch functions remain the app's.
- Fire reader coordinates use local east/north, not scene x/z. A pure read of the unchanged fire map confirms CourtHouse E516,N−328catches at1871-10-09T01:29: Tuesday08:30is`burnt`, Sunday20:50is`before`, reset is`none`. The harness requires those phases along with actual burnt-tree counts.
- Every explicitly requested camera must exist; absent runtime vine placement cannot silently turn a requested vine review into a garden-only pass.

## Bounded final commands

`run_living_flora_review_case.py` plans all eight year/viewport cases without launching a browser. With`--execute --case YEAR-VIEWPORT`, it runs exactly one original590s-capped child, captures its immutable invocation/log/report hashes and retains negatives. It requires the actual final head, tree, and completed independent publication; it has no stale b05a source default.

```sh
# Inspect the eight command arrays; this launches no browser.
python3 /workspace/work/run_living_flora_review_case.py \
  --head ACTUAL_FINAL_HEAD --tree ACTUAL_FINAL_TREE \
  --site ACTUAL_FROZEN_PUBLISHED_ROOT \
  --out-root /workspace/work/living-flora-final-visuals

# One bounded call, only after parent supplies final pins and permits execution.
python3 /workspace/work/run_living_flora_review_case.py \
  --head ACTUAL_FINAL_HEAD --tree ACTUAL_FINAL_TREE \
  --site ACTUAL_FROZEN_PUBLISHED_ROOT \
  --out-root /workspace/work/living-flora-final-visuals \
  --case 1835-desktop --execute
```

Cases:`1812-desktop`,`1812-mobile`,`1835-desktop`,`1835-mobile`,`1904-desktop`,`1904-mobile`,`1871-desktop`,`1871-mobile`. The same optional tiers/seasons/stands/captures/motion/fire switches can split a slow case with a fresh suffix, retaining its negative predecessor. None of these supplemental calls changes original Native/smoke/performance workflows or claims a hardware FPS result.
