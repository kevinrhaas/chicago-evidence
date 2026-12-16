# Portable humans · 16 December 2026

The review covers 46 items. [H03](https://github.com/kevinrhaas/chicago/pull/2974) shipped. The other 45 retain at least one unverified requirement. H23 stays with T-3553. The [programme](https://github.com/kevinrhaas/chicago-tickets/blob/main/PEOPLE-REALISM.md) assigns shared checks to one owner. Blender remains the source for authored assets. These checks focus on the browser.

## Quarter-speed follow-up

[H04 Metal playback](H04-Metal-QA/REPLAY-STATUS.md) and [matched results for T-4393](T4393-Metal-comparison/README.md) cover 105 dressed walks each. [PR #3016](https://github.com/kevinrhaas/chicago/pull/3016) contains the diagnostic. [PR #3015](https://github.com/kevinrhaas/chicago/pull/3015) contains the pedestrian changes. The initial inventory below predates this follow-up.

Every baseline CPU event now has a classification against rendered playback. One extra swing appeared in the dressed pass. No steady-load event crossed 10 mm on either build. Check the [matched examples](T4393-Metal-comparison/matched-examples.csv) for landing and release. The [review priority list](H04-Metal-QA/review-priority.csv) is for the separate H28 question of visible sliding. A motion label by itself does not establish a defect.

## How to read the results

* The merged reference for the fresh CPU checks is [04a82cd10](https://github.com/kevinrhaas/chicago/commit/04a82cd103b2cc5de632574bfe843a71bbc61f70). The audit also checked [152238c95](https://github.com/kevinrhaas/chicago/commit/152238c9521877672e541d1c75d176178ef6f38a). The 140 model files match. T-4393 and the T-4290 diagnostics were candidates at the time of this review. Keep their results separate from shipped changes.
* [Reference gallery](People-Mac/Gallery.md) · [Reference grades](People-Mac/Reference-review.md) · [Two visual reviews](People-Mac/Visual-review.md). All 108 image hashes match the earlier 6b51c2c1a9 reference. These are rendered research views. Poses and expressions are reconstructions.
* [Route measurements](H01-pr2978-routes.csv) are historical M5 Max Metal summaries for PR #2978. The four routes use 1812, 1835, 1871 and 1904. The [cold-load comparison](H40-pr3005-cold.csv) is from PR #3005 on three streets, with four launches per version per street. These measure scene submissions. CPU tests at fixed steps measure animation quality only.
* From chicago/4d, run the named project tests with Node. Additional probes in [portrait-checks](portrait-checks) and [grace-tests](grace-tests) use the same working directory. [Hand observations](grace-tests/summary.json) measure rider finger rotation separately from driver and pedestrian poses. [Wardrobe, crowd and budget logs](tests) include the baseline and the explicitly named candidate checks.
* To regenerate [geometry.csv](geometry.csv) and [primitives.csv](primitives.csv), run the archived geometry.py from chicago/4d with a new output directory as its argument. Counts describe the stored meshes before runtime clustering, culling or material passes. The two increasing levels match the explicit standing and seated clothing retention rule. See the [regeneration test](tests/retention.log).

* [H04 phase summaries](H04/phase-summary.csv) and [pending review index](H04/review.csv) describe simulated 30, 60 and 120 Hz walks on 152238c95 with the [diagnostic patch](H04/diagnostics.patch). The 1,866 segments form 432 windows. Replay links target a local checkout served on port 3444. An automated flag is a request for visual review.

* [Hair budget experiment](H17/README.md) compares competing requests under the same head and triangle limits. This is an isolated prototype.

* [Mounted grip](grip/README.md) and [60 Hz pickup and release](grip-next/README.md) isolate H21 from the separate LOD2 habit issue under H26. Both are CPU prototypes.

## Review by acceptance criterion

## H01 · T-4287

[Open ticket T-4287](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4287-people-h01-establish-a-reproducible-high-end-bas.md)

The M5 Max Metal run for [#2978](https://github.com/kevinrhaas/chicago/pull/2978) recorded 26 one-minute samples on four routes with matched Full and Ultra settings. Full p95 / p99 submission intervals were 25.1 / 27.2 ms on Prairie and 71.0 / 126.6 ms at the fire. No route met the proposed 1440p120 targets.

Rechecked the archived Full and Ultra route aggregates. Use the crossing and cold-load results only for those specific workloads.

Repeat on quiet hardware against updated dev, with a separate presentation trace and a supported 4K60 display. Supply one baseline to H05, H40, H41 and H42.

## H03 · T-4289

[Open ticket T-4289](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4289-people-h03-correct-middle-distance-stride-and-fo.md)

H03 is done in PR [#2974](https://github.com/kevinrhaas/chicago/pull/2974). The 35-body sweep passed 315 combinations with 1.63 mm worst median loaded-sole drift. PR [#2978](https://github.com/kevinrhaas/chicago/pull/2978) adds repeated 28 m crossings. T-4393 preserves the sweep.

tools/test_crowd_stride.mjs, test_fire_crowd.mjs and test_crowd_crossings.mjs passed.

Retain the stride and fire regressions. Track the visible fade separately under H33.

## H04 · T-4290

[Open ticket T-4290](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4290-people-h04-separate-touchdown-and-toe-off-from-p.md)

On the 152238c95 diagnostic branch, 105 CPU walks produced 1,866 candidate segments. Of these, 1,245 were low swing, 621 were transitions and none were steady load. The legacy 60 Hz window sums 70 mm for John and 64 mm for Mary. That window includes contact boundaries.

tools/test_human_gait.mjs passed the 4 mm turn limit. The new test_human_walk_contacts.mjs passed. See outputs/People-Contact/phase/final/review.html and phase-summary.csv.

Verify the quarter-speed clips, classify every event over 10 mm and forward only confirmed faults to H28. Keep the 4 mm turn test. The diagnostic does not change the solver.

## H02 · T-4288

[Open ticket T-4288](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4288-people-h02-build-a-reference-and-review-set.md)

H02 uses PR [#1754](https://github.com/kevinrhaas/chicago/pull/1754)’s matched stage. Verified all 108 Metal PNG hashes at 6b51c2c1a9 across six roles, six views and three distances. People-Mac/Reference-review.md grades the references. Visual-review.md records two agent reviews and State Street at 5, 15 and 30 s.

tools/test_people_match.mjs passed. See portrait-checks/H02.json and People-Mac/references/frames.jsonl.

Add licensed movement references, a voiced line and matched motion review. Recheck the agreed issues against current dev. The archived walk and talk views are single poses.

## H05 · T-4291

[Open ticket T-4291](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4291-people-h05-give-strong-desktops-independent-peop.md)

The local restoration patch tracked the level Full would have selected. Six prior desktop and touch comparisons restored the exact Full image. Dev still exposes the graphics switch without the independent people budget.

test_ultra and test_human_lod_park passed on the merged reference.

Rebase the restoration fix after the H01 baseline. Test live toggles, memory release and lower-tier defaults on real devices, then expose active budgets for H06 and H07.

## H06 · T-4292

[Open ticket T-4292](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4292-people-h06-keep-multiple-nearby-faces-sharp.md)

The earlier four-page prototype avoided repeat uploads across 20 nearest-person swaps. Merged photo-face-pages.js still sets residentPages to 1 and pageBytes to 5,600,000.

test_photo_face_rollout and test_human_skin passed for the existing one-page path.

Integrate behind the independent H05 budget. Repeat the four-person scene, speaker priority, eviction, failure and context restoration checks. Keep one page on limited devices.

## H07 · T-4293

[Open ticket T-4293](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4293-people-h07-prepare-a-person-before-the-camera-ar.md)

The earlier local Prairie fixture reached 99.70% requested detail inside 20 m and zero warm stand-in seconds inside 10 m. [#2986](https://github.com/kevinrhaas/chicago/pull/2986) and [#2999](https://github.com/kevinrhaas/chicago/pull/2999) shipped preparation changes. The prototype result predates both.

test_jaunt_hosts, test_human_preparation_memory and test_human_cloth_worker passed.

Repeat the route on the shipped worker path, including real speech start and timeout. Measure queue depth, cold readiness, camera prediction and stale cancellation. H36 owns door occlusion.

## H08 · T-4294

[Open ticket T-4294](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4294-people-h08-prove-a-close-up-head-and-outfit-toge.md)

H08 can reuse skin and eyelid work from PR [#2495](https://github.com/kevinrhaas/chicago/pull/2495), John’s coat and Mary’s apron from [#2993](https://github.com/kevinrhaas/chicago/pull/2993) and neckline work from [#3005](https://github.com/kevinrhaas/chicago/pull/3005). The 286 paired Metal frames in [#2993](https://github.com/kevinrhaas/chicago/pull/2993) cover six people. T-4393 adds Frances’s sleeve and expression motion.

tools/test_human_skin.mjs and test_people_match.mjs passed. See PR [#2993](https://github.com/kevinrhaas/chicago/pull/2993).

After H02, build a switchable John and Mary pair in Blender and the web scene. Record talking and turntable views at 1.5 and 3 m in sun and shade. Check sockets, hair attachment, jaw, collars and identity. Blind preference must reach 8 of 10.

## H40 · T-4325

[Open ticket T-4325](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4325-people-h40-reduce-animation-stalls-on-busy-stree.md)

Reuse the sliced shared builds in [#2978](https://github.com/kevinrhaas/chicago/pull/2978), the arrival changes in [#2986](https://github.com/kevinrhaas/chicago/pull/2986) and the Full preparation worker in [#2999](https://github.com/kevinrhaas/chicago/pull/2999). [#3005](https://github.com/kevinrhaas/chicago/pull/3005) preserved peak counts on Lake, fire and Prairie. Its longest cold frames were 155, 211 and 172 ms respectively.

test_crowd_build_pacing, test_human_cloth_worker and test_crowd passed. Whole-frame intervals cannot assign CPU cost to people.

On one quiet reference run, attribute long frames to skeleton, variation, cloth, expression and preparation. Report CPU p95 and any people work over 50 ms after warmup with identical visible IDs. Send host detail timing to H07.

## H41 · T-4326

[Open ticket T-4326](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4326-people-h41-audit-draw-calls-mesh-levels-and-memo.md)

The export inventory covers all 140 non-fixture GLBs. Only the driver and Bardwell grow from LOD2 to LOD3, by 1,287 and 1,170 triangles. Both retain LOD0 shirts and trousers through human_garment_retention.py. Both still use nine primitives and nine materials. Skinned vertex counts also rise, even as file sizes fall.

Regenerated the mesh and primitive reports and passed test_human_garment_retention.py against all four derivatives. Static primitives are not draw-call timings.

Preserve the garment fit. Measure GPU time and upload reuse before changing the retained pieces. Run ten loops, count duplicate uploads and verify that memory plateaus within 5%.

## H19 · T-4305

[Open ticket T-4305](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4305-people-h19-audit-likeness-provenance-before-roll.md)

H19 reuses PR [#2478](https://github.com/kevinrhaas/chicago/pull/2478)’s year audit and [#2602](https://github.com/kevinrhaas/chicago/pull/2602)’s visitor protections. All 411 catalogue rows have labels and texture-source records marked cleared. The 29 mapped records comprise 20 own portraits, four owner references and five stand-ins. George A. McKinlock and Henry H. Walker lack attested scene ages.

tools/test_photo_people.py, test_historical_photo_faces.mjs, test_photo_appearance.mjs and test_photo_face_deployment.mjs passed. See portrait-checks/catalog.json.

After H02, review both age flags and preserve explicit uncertainty. Confirm rights and labelling per upgrade with appropriate period and community review. Retain child exclusions and personal overrides across eras. Metadata checks alone cannot grant clearance.

## H27 · T-4312

[Open ticket T-4312](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4312-people-h27-build-a-reference-motion-library.md)

H27 remains open. Of 35 non-fixture LOD0 bodies in assets/humans/web, 32 embed only idle and walk. Three add seated driving. Normative gait curves in data/humans/gait are useful comparison material.

LOD0 GLB animation inventory on 152238c95. No approved comparison corpus found.

Capture or license the six reference profiles, document rights, root motion and contacts, then compare the solver and verify one-frame marker alignment at 60 Hz and seamless loops.

## H09 · T-4295

[Open ticket T-4295](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4295-people-h09-fit-head-shape-in-profile-and-express.md)

H09 has six-view intake and fitted blinks from PR [#2478](https://github.com/kevinrhaas/chicago/pull/2478), eyelid smoothing from [#2495](https://github.com/kevinrhaas/chicago/pull/2495) and 29 protected portrait references. Runtime variation preserves individual fits across detail levels.

tools/test_human_variation.mjs, test_human_morph_measure.mjs, test_historical_photo_faces.mjs and test_photo_people.py passed.

After H08, measure eyes, nose, mouth and chin in front and both profiles against documented views within 3% of head width. Flag missing views. Review ear and cheek volume, asymmetry and seams during blink, smile and jaw opening.

## H10 · T-4296

[Open ticket T-4296](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4296-people-h10-raise-usable-face-texture-resolution.md)

H10 inherits PRs [#2355](https://github.com/kevinrhaas/chicago/pull/2355) and [#2371](https://github.com/kevinrhaas/chicago/pull/2371). All three runtime catalogues still use 256 px tiles with 8 px padding. photo-face-pages.js admits one nearby 1024 px page within 6 m. The Mac settings experiment was separate.

tools/test_photo_face_library.py, test_photo_face_rollout.mjs and test_photo_face_deployment.mjs passed. See portrait-checks/catalog.json.

After H06 and H08, qualify licensed originals, isolate hair and brows, and measure usable source texels per output pixel at 1.5 m. Require at least 1 across central features or document exceptions. Reverse light and inspect mips, bleed, repeated brows and baked glints.

## H11 · T-4297

[Open ticket T-4297](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4297-people-h11-make-skin-respond-to-light-as-skin.md)

H11 inherits procedural pores, scatter, sheen and roughness from PR [#1748](https://github.com/kevinrhaas/chicago/pull/1748). PR [#2495](https://github.com/kevinrhaas/chicago/pull/2495) softened mottling and joined facial and neck tone. Deployment tests check exposed skin gains.

tools/test_human_skin.mjs and test_photo_face_deployment.mjs passed.

After H09 and H10, calibrate albedo, micro-normal, thickness, diffusion and ear transmission. Compare face, neck, hands and ears in overcast, backlight and lamplight across ages and complexions. Check jaw seams, wax sheen, fixed shadows and H05 cost.

## H12 · T-4298

[Open ticket T-4298](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4298-people-h12-seat-and-light-the-eyes-correctly.md)

H12 inherits corneal shading and pupil work from PRs [#1763](https://github.com/kevinrhaas/chicago/pull/1763) and [#2453](https://github.com/kevinrhaas/chicago/pull/2453) and moving iris targets from [#3005](https://github.com/kevinrhaas/chicago/pull/3005). On merged code across 35 bodies, four detail levels and nine directions, peak gaze error was 0.85° at 1 m and 0.83° at 3 m. All 1,108 blinks per distance reached full weight.

tools/test_human_skin.mjs and test_human_life.mjs passed. See portrait-checks/gaze.json for the additional CPU sweep.

After H09, verify physical lid contact, tear line, iris depth, clipping, leaks, shaded pupils and moving-light catchlights at both distances. Include spectacles, lashes and hats. Blink weights alone cannot prove visual closure.

## H14 · T-4300

[Open ticket T-4300](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4300-people-h14-articulate-speech-and-facial-emotion.md)

H14 inherits six face fields, neutral restoration, blink and voice handling, and the four-head Full cap from PR [#2546](https://github.com/kevinrhaas/chicago/pull/2546). T-4393 staggers upper and lower face timing and smooths two fitted smiles. It uses the same six fields.

tools/test_human_expression.mjs and test_human_mouth.mjs passed.

After H09, add independent lips, asymmetric brows, cheek and lid corrections. Test six speaking and blinking heads in neutral, greeting, smile, concentration and surprise. Verify exact reset, tooth attachment, clearance and four-head fallback.

## H15 · T-4301

[Open ticket T-4301](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4301-people-h15-drive-lips-from-timed-sounds.md)

H15 has PR [#1975](https://github.com/kevinrhaas/chicago/pull/1975)’s talk and gesture foundation. jaunt-hosts.js and human-mouth.js still drive the jaw from voice level or an automatic beat. T-4393 adds no timed phonemes.

tools/test_jaunt_hosts.mjs and test_human_mouth.mjs passed for existing controls.

After H14, review timing on three voiced stops, blend sounds into lip, jaw, tooth and tongue poses, and preserve unaligned audio fallback. Test closure, vowels, pauses, interrupt, seek, language changes and silence. Require closure median below 50 ms and p95 below 90 ms.

## H16 · T-4302

[Open ticket T-4302](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4302-people-h16-rebuild-hairlines-moustaches-and-side.md)

H16 already has strand cards, facial roots, scalp coverage and tapered temples from PRs [#1763](https://github.com/kevinrhaas/chicago/pull/1763), [#2495](https://github.com/kevinrhaas/chicago/pull/2495), [#2546](https://github.com/kevinrhaas/chicago/pull/2546) and [#2993](https://github.com/kevinrhaas/chicago/pull/2993). All 104 moustache roots in the static test matched within 4.1 mm.

tools/test_human_hair.mjs and test_human_scalp_coverage.mjs passed. Static root placement does not establish moving clearance.

After H08, verify John’s upper lip in speech and the 1812 hairline under backlight. Check fibre highlights and density around a full rotation. Inspect scalp gaps, penetration and edge crawl in a 10 s pan.

## H20 · T-4306

[Open ticket T-4306](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4306-people-h20-improve-shoulders-wrists-and-weight-b.md)

Dev [#2546](https://github.com/kevinrhaas/chicago/pull/2546), [#2993](https://github.com/kevinrhaas/chicago/pull/2993) and [#3005](https://github.com/kevinrhaas/chicago/pull/3005) improve hands, wrist alignment, knee motion and sleeve fit. All 140 non-fixture bodies across four levels retain 56 joints. T-4393 separately eases greeting twist and Frances’s shoulders.

Export header audit, test_human_sleeve.mjs, test_human_actions.mjs and test_human_arms_whole.mjs.

Compare wrist twist, overhead reach, lift, kneel, sit and stride across builds and tiers. Check skin, glove and sleeve weights, joint volume, holes, spikes and clip binding in matched motion.

## H21 · T-4307

[Open ticket T-4307](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4307-people-h21-make-hands-hold-objects-and-reins.md)

Dev [#2546](https://github.com/kevinrhaas/chicago/pull/2546) and [#3005](https://github.com/kevinrhaas/chicago/pull/3005) cover carrying and seated drivers. The separate rider solve leaves all 15 finger joints unchanged in 3,008 hand samples. T-4393 improves free gestures but leaves rider-pose.js unchanged.

test_riding.mjs passes 741 checks. grace-tests/probe.mjs measures finger rotations that the wrist checks miss. See also test_driver_life.mjs and test_human_tasks.mjs.

Add grip sockets, curl, thumb opposition and wrist limits for reins, tools and baskets. Check hoe orientation and hip rest. Measure pickup through release at 60 Hz, p95 palm error below 10 mm, no inversion, missed handoff or penetration.

## H22 · T-4308

[Open ticket T-4308](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4308-people-h22-correct-collars-cuffs-ties-and-apron-.md)

Dev [#2165](https://github.com/kevinrhaas/chicago/pull/2165), [#2171](https://github.com/kevinrhaas/chicago/pull/2171), [#2993](https://github.com/kevinrhaas/chicago/pull/2993) and [#3005](https://github.com/kevinrhaas/chicago/pull/3005) improve collars, cuffs and seams. CPU tests pass 84 faired edges and 272 sleeve hems. T-4393 separately reduces Frances’s sharp sleeve folds from 184 to 60 and 72 at the two nearest levels.

test_human_collar.mjs, test_human_sleeve.mjs and test_human_drape.mjs. The last includes the T-4393 fold check on the candidate.

Review John, Mary, Patrick and three additional roles at 1.5, 3 and 10 m through turns, deep breaths and reaches. Verify neckwear, stripe direction and apron attachment against dated plates. Check for floating trim, gaps or sharp cuts.

## H24 · T-4309

[Open ticket T-4309](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4309-people-h24-differentiate-wool-cotton-silk-felt-a.md)

Dev [#1733](https://github.com/kevinrhaas/chicago/pull/1733) and [#2378](https://github.com/kevinrhaas/chicago/pull/2378) supply weave, sheen and hat finishes in fabric.js, including distance filtering. test_fabric.mjs passes shader integration. T-4393 leaves materials unchanged.

test_fabric.mjs checks garments and hats, program reuse and shader hooks. It excludes shoes.

Use identical moving light on wool, cotton, silk, felt and leather. Two reviewers must each distinguish at least four. Verify dark lapels, brass and slow-pan flicker.

## H28 · T-4313

[Open ticket T-4313](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4313-people-h28-fix-confirmed-landing-and-release-err.md)

H28 has partial coverage from PR [#3005](https://github.com/kevinrhaas/chicago/pull/3005). On T-4393 the worst LOD0 shoe depth falls from 5.4 to 0.3 mm at 120 Hz, and 30 Hz peak shoe rotation falls from 20.39° to 14.62°. These are separate CPU probes.

tools/test_human_gait.mjs passed.

Use H04 reviewed events and H27 references. Measure per-stance drift at most 10 mm, p95 penetration at most 5 mm and visible sweep during slow replay. Record false positives.

## H29 · T-4314

[Open ticket T-4314](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4314-people-h29-make-starts-stops-and-pivots-carry-mo.md)

H29 is partial. PR [#3005](https://github.com/kevinrhaas/chicago/pull/3005) added stop continuity checks. T-4393 reduces maximum stop pelvis change from 1.61 to 1.31 mm but median knee motion rises slightly.

tools/test_human_gait.mjs and test_human_kerbs.mjs passed, including 16 kerb and doorway checks.

Replay 45°, 90° and 180° turns, door stops, false starts and interrupted paths at all three rates. Check planted spins, double steps, single-frame jumps and endpoint error under 5 cm.

## H33 · T-4318

[Open ticket T-4318](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4318-people-h33-keep-gait-and-appearance-through-hand.md)

H33 is partial after PRs [#2978](https://github.com/kevinrhaas/chicago/pull/2978) and [#2986](https://github.com/kevinrhaas/chicago/pull/2986). Six CPU cases each crossed the near boundary 20 times each way. No missing, reversed or doubled frames. Maximum drawn-phase error was 1.144% and root error below 0.001 mm. Prior Metal evidence records 320 transitions.

tools/test_crowd_crossings.mjs passed on merged code and T-4393. See ground-crowd_crossings.log.

Check both visible boundaries on current dev for outfit, silhouette, knot, carrying pose and real step continuity during reversal. T-4393 improves shared soles without proving card or fade appearance.

## H38 · T-4323

[Open ticket T-4323](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4323-people-h38-connect-people-to-pavement-and-interi.md)

Dev [#2726](https://github.com/kevinrhaas/chicago/pull/2726) and [#2928](https://github.com/kevinrhaas/chicago/pull/2928) add figure lighting and correct night glow. test_figure_light.mjs passes 4,112 checks. T-4393 adjusts shoe motion without changing lighting.

test_figure_light.mjs tests light maps, falloff and shader integration. It cannot establish visual continuity.

Capture one matched sun to shade to lamp route including window and fire exposure. Check eye and skin colour, dark folds, shoe contact shadows, hat occlusion, indirect light and actor to crowd transitions.

## H44 · T-4329

[Open ticket T-4329](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4329-people-h44-automate-visual-and-motion-regression.md)

Dev [#2974](https://github.com/kevinrhaas/chicago/pull/2974), [#2993](https://github.com/kevinrhaas/chicago/pull/2993) and [#3005](https://github.com/kevinrhaas/chicago/pull/3005) supply motion checks. qa_people_motion_t3553.mjs reports jumps, pops and overlaps. T-4393 catches John’s old wrist jump on the first frame but covers only selected faults.

tools/qa_people_motion_t3553.mjs exits on page or run errors. test_human_arms_whole.mjs has a fault self-test. T-4393 adds an old-module failure and candidate pass.

Inject phase slip, contact, pose jumps, page churn, visible substitutions and timing defects. Detect all, save each failing frame and neighbours, verify three agreeing clean repeats and enforce confirmed errors in CI. Keep art review separate.

## H45 · T-4330

[Open ticket T-4330](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4330-people-h45-prove-one-complete-street-encounter.md)

Dev [#2999](https://github.com/kevinrhaas/chicago/pull/2999) measured loader callbacks. [#2993](https://github.com/kevinrhaas/chicago/pull/2993) and [#3005](https://github.com/kevinrhaas/chicago/pull/3005) cover selected walking shots. T-4393 adds matched greeting and jacket views. These are pieces of the encounter.

tools/measure_people_ready.mjs and T-4359 post-merge loader evidence. The loader proof excludes street rendering.

Record uncut 60 s before and after on Prairie Avenue with John, Mary, another face page, conversation, task and departure. Require fixed settings, native stills, H01 timing, no warm people stall over 50 ms, at least 8 of 10 blind votes and zero critical contact, identity or continuity faults.

## H13 · T-4299

[Open ticket T-4299](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4299-people-h13-move-eyes-lids-head-and-shoulders-tog.md)

H13 has convergence and timed gaze from PRs [#2453](https://github.com/kevinrhaas/chicago/pull/2453) and [#3005](https://github.com/kevinrhaas/chicago/pull/3005). The latter reduced the worst 0.8 m nod error from 13.2° to 0.85°. Separately, T-4393 reduced walking nod error from 2.27° to 0.85° and eliminated held-frame shoulder jumps.

tools/test_human_life.mjs passed. See [#3005](https://github.com/kevinrhaas/chicago/pull/3005) and the T-4393 walking probe.

After H12, test target priority by activity and speaker during two-person dialogue, a passing visitor and a stationary group for 30 s. Require holds within 3° and review synchronized blinks, eye snaps, oscillation and excessive visitor tracking.

## H17 · T-4303

[Open ticket T-4303](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4303-people-h17-preserve-hair-under-motion-and-hats.md)

H17 builds on PRs [#2371](https://github.com/kevinrhaas/chicago/pull/2371), [#2546](https://github.com/kevinrhaas/chicago/pull/2546) and [#2993](https://github.com/kevinrhaas/chicago/pull/2993). At 30, 60 and 120 Hz, synthetic turns and gusts stayed within 2 mm tied and 5.94 mm loose. In a 17-head Full transfer the outgoing layer switched off and reset about 1.97 mm of tip offset in one frame each time. In an isolated CPU prototype, the largest commanded density change at 120 Hz fell from 100 to 6.25 percentage points. The incoming layer took 233–258 ms to reach full density. Pixel coverage still needs a GPU test.

tools/test_human_hair_dynamics.mjs and test_human_hair.mjs passed. Reproduce the gap with portrait-checks/hair-budget.mjs.

Coordinate with H16 and H05 before integration. Scale by projected size, smooth budget transfers, and verify measured root drift within 2 mm, hat, ear and collar clearance, pause recovery and tied restraint on actual heads. Tip offset is distinct from root drift.

## H18 · T-4304

[Open ticket T-4304](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4304-people-h18-reduce-repeated-faces-within-a-street.md)

H18 has deterministic identities from PRs [#2355](https://github.com/kevinrhaas/chicago/pull/2355) and [#2371](https://github.com/kevinrhaas/chicago/pull/2371). The rollout fixture still assigns 50 faces to 1,046 generic people. Of 14,317 pairs of 1871 home marks within 15 m, 514 shared a face and body asset. These are static locations, with no proof of simultaneous identical outfits or gait.

tools/test_photo_face_rollout.mjs and test_photo_face_deployment.mjs passed. See portrait-checks/h18.mjs and h18.json.

After H02, sample ten seeded routes per era. Count complete face, build, wardrobe and gait matches within 15 m. Eliminate avoidable repeats with compatible licensed options and report exceptions. Check identity and age across reloads, distances and outfits.

## H23 · T-3553

[Open ticket T-3553](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-3500-3749/T-3553-finish-people-s-clothing-no-breakthrough-in-moti.md)

Dev [#1979](https://github.com/kevinrhaas/chicago/pull/1979), [#2133](https://github.com/kevinrhaas/chicago/pull/2133), [#2165](https://github.com/kevinrhaas/chicago/pull/2165) and [#2171](https://github.com/kevinrhaas/chicago/pull/2171) cover drape, seat ease and six-role reviews at 3 and 10 m. T-4393 targets one jacket and greeting motion. Some raw garment intersections at rest and the hip remain.

T-3553-clothing-r2-2026-11-17, test_human_sleeve.mjs, test_human_regulars.mjs and test_human_waist.mjs.

Retain H23 and P10. Review front, side, back and seated views with dated plates, including Potawatomi borders, bending uniform trim, 1835 dresses and uncertain sleeves. Verify cut, layers and clearance. Link H46 scene pairs and phone budgets.

## H25 · T-4310

[Open ticket T-4310](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4310-people-h25-give-skirts-aprons-and-tails-weight.md)

Dev [#1979](https://github.com/kevinrhaas/chicago/pull/1979), [#2133](https://github.com/kevinrhaas/chicago/pull/2133) and [#2171](https://github.com/kevinrhaas/chicago/pull/2171) cover leg clearance, apron fastenings and walking hems. T-4393 addresses Frances’s upper sleeve only.

test_human_skirt.mjs and test_human_drape.mjs cover sampled poses. They lack the required transition and rate matrix.

Run 20 transitions per role at three rates across stairs, turns, benches, acceleration and raised arms. Include the coachman’s underarm. Preserve rest drape with p95 hem divergence below 2 cm and no sustained penetration, hovering or unstable recovery.

## H26 · T-4311

[Open ticket T-4311](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4311-people-h26-fit-seated-riders-and-passengers.md)

Dev [#2169](https://github.com/kevinrhaas/chicago/pull/2169) and [#2175](https://github.com/kevinrhaas/chicago/pull/2175) cover sidesaddle drape, tack, reach and riding. The pelvis matches the supplied moving target in all 1,504 sampled poses. The hands remain open. T-4393 leaves riding and cabins unchanged.

test_riding.mjs and grace-tests/probe.mjs. test_human_seat.mjs checks the shape of trousers.

Verify physical seat error within 15 mm and foot support through sit, board, ride and alight. Use H21 grips. Check astride clothing coverage, riding habit and Brougham corners from inside and outside.

## H30 · T-4315

[Open ticket T-4315](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4315-people-h30-plant-feet-independently-on-real-grou.md)

H30 is partial. PR [#2993](https://github.com/kevinrhaas/chicago/pull/2993) samples stepped support and the gait suite covers a moving deck. T-4393 improves flat shoe height only. It still permits a brief 11.82 mm gap on an interpolated child walk.

tools/test_crowd_stride.mjs, test_human_kerbs.mjs and test_human_gait.mjs passed.

Trace heel and toe on real treads, slopes, planks and decks both ways. Check Pullman’s 23 cm drop, the 1812 runner destination and far edge visibility. Report p95 gaps and penetration below 10 mm.

## H31 · T-4316

[Open ticket T-4316](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4316-people-h31-give-movement-individual-weight-and-t.md)

H31 is partial. PR [#2982](https://github.com/kevinrhaas/chicago/pull/2982) added attention variation and PR [#3005](https://github.com/kevinrhaas/chicago/pull/3005) refined motion. Cadence varies by profile. T-4393 preserves body-specific pace.

tools/test_human_life.mjs and test_human_gait.mjs passed.

Compare ten simultaneous walkers and 45 seconds of waiting. Show load-dependent posture, child reference ranges and no repeated gestures on neighboring beats.

## H32 · T-4317

[Open ticket T-4317](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4317-people-h32-connect-work-idle-and-locomotion.md)

H32 is partial. The current task fixture recognizes 343 of 349 work spans across 43 kinds. PR [#2986](https://github.com/kevinrhaas/chicago/pull/2986) preserves the shoulder bundle anchor in handoffs.

tools/test_human_tasks.mjs, test_human_actions.mjs and test_crowd_crossings.mjs passed.

Reconcile all six unassigned spans against the five originally flagged. Document rests or add tasks. Repeat ten interruptions with support, basket, tool release and single attachment checks.

## H34 · T-4319

[Open ticket T-4319](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4319-people-h34-smooth-distant-poses-and-card-movemen.md)

H34 is partial. PR [#2974](https://github.com/kevinrhaas/chicago/pull/2974) provides eight interpolated shared walk samples. renderers/web/js/crowd.js still bakes idle and two walking poses for cards.

tools/test_crowd_stride.mjs and test_fire_crowd.mjs passed. These are CPU checks.

Run matched 4K lateral pan and follow shots with projected heights and costs at 30, 50, 70 and 110 m. Check freeze, heading changes, props, stop, run and seated silhouettes, including fallback budgets.

## H35 · T-4320

[Open ticket T-4320](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4320-people-h35-anticipate-other-people-and-transport.md)

H35 is partial. PR [#2929](https://github.com/kevinrhaas/chicago/pull/2929) added horse-team avoidance. The spacing regression replays 1,122 spans on the 1812 plan.

tools/test_human_spacing.mjs and test_human_days_routing.mjs passed.

Run 100 seeded crossings covering the garrison door, busy 1871 and Prairie traffic. Measure overlap beyond 5 cm for 0.2 s, stand-offs over 5 s and sideways skating.

## H36 · T-4321

[Open ticket T-4321](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4321-people-h36-stage-entrances-and-exits-continuousl.md)

H36 is partial. The kerb and routing suites exercise doors and cold arrivals. No current occlusion study covers the requested matrix.

tools/test_human_kerbs.mjs and test_human_days_routing.mjs passed.

Record 20 entry and exit cycles at plain, opening and blocked doors. Check identity continuity, approach, handle, leaf, threshold occlusion and cast preload at slow arrivals.

## H39 · T-4324

[Open ticket T-4324](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4324-people-h39-stabilize-thin-edges-in-motion.md)

Dev [#376](https://github.com/kevinrhaas/chicago/pull/376) enables multisampling. [#2993](https://github.com/kevinrhaas/chicago/pull/2993) and [#3005](https://github.com/kevinrhaas/chicago/pull/3005) improve visible joins. T-4393 refines a sleeve surface. None establishes a tracked edge change at 1440p and 4K.

main.js and tools/measure_phone_aa.mjs document the older phone baseline. The paired desktop pans remain outstanding.

Compare matched pans against current multisampling at both resolutions. Reduce tracked flicker by 30% or meet the agreed floor with no doubled fingers, hair, glasses or lace through cuts. Require prior poses and reset checks for temporal sampling.

## H42 · T-4327

[Open ticket T-4327](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4327-people-h42-protect-motion-under-changing-gpu-loa.md)

[#2967](https://github.com/kevinrhaas/chicago/pull/2967) added frame-time control for crowd detail. The merged governor and budget policies have automated coverage. H01 still shows missed frame targets on the full street.

test_frame_governor passed 26 checks. test_render_budget passed 10 policy and transition checks.

Use H01 and H40 traces for matched fixed and adaptive turns, entries and idle periods. Record active dimensions, speaker pose cadence, population and cooldown transitions. Verify the chosen display target.

## H37 · T-4322

[Open ticket T-4322](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4322-people-h37-make-groups-respond-to-one-another.md)

H37 is partial. PR [#2969](https://github.com/kevinrhaas/chicago/pull/2969) adds passing conversations in 1871 and PR [#2982](https://github.com/kevinrhaas/chicago/pull/2982) directs attention. The current fixture covers 865 rounds of talk.

tools/test_human_rounds.mjs and test_human_life.mjs passed.

Review 60-second household, queue, work and play interactions across years. Verify listeners, interruptions, personal space, group pace and freedom from synchronized gestures or staring.

## H43 · T-4328

[Open ticket T-4328](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4328-people-h43-add-weather-and-wear-by-material.md)

H43 can reuse PR [#2466](https://github.com/kevinrhaas/chicago/pull/2466)’s seasonal clothing and fabric.js weave, sheen and static wear. T-4393 changes sleeve shape only. No linked exposure and drying sequence was found.

tools/test_fabric.mjs passed for current garments and hats.

After H24 and H38, model deterministic dampness, dust, mud and wear by material, weather and job. Film a worker and passerby dry, wet and recovering at 3 and 10 m. Check indoor causes, repeated stains, popping and material differences.

## H46 · T-4331

[Open ticket T-4331](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4331-people-h46-roll-out-and-certify-all-four-scenes.md)

Dev [#2974](https://github.com/kevinrhaas/chicago/pull/2974), [#2993](https://github.com/kevinrhaas/chicago/pull/2993) and [#3005](https://github.com/kevinrhaas/chicago/pull/3005) provide reusable checks. The export audit found 35 bodies at four levels. T-4393 adds focused comparisons without four-era certification.

tools/qa_people_motion_t3553.mjs, tools/measure_frame_costs.mjs and grace-tests/exports.json. No complete hardware approval set verified.

After H45, verify every body and level and sample every role in motion. Sign off 1812, 1835, 1871 and 1904 on target hardware with 1280×800 and 390×780 pairs. Check weaker devices, counts, rights and newer shared scenes. Publish exceptions and rollback settings.
