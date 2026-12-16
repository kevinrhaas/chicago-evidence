# H02 · T-4288 · Reference capture and review

This is a working capture plan for the Mac session. It uses [dev 6b51c2c1a9](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/AGENTS.md), the [people stage](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/tools/people_match_stage.html) and the attached [capture runner](reference-capture.mjs). The gates below still need a complete capture run and independent review. Record the actual hash on both versions and keep the source checkout clean for each run.

## What each reference supports

Each name links to the instance selected for the stage. All six depictions are graded **reconstructed** in the project. A portrait can support a facial comparison without establishing that day's clothes, colours, mannerisms or posture. A later image is a visual analogy only. Follow the rights entry of each source before extracting or republishing images.

| Key and role | Reference and scope | Inspect first |
|---|---|---|
| john · [John Glessner, 1904](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/humans/instances/1904/hi_glessner_john_j_1904.json) | **Own portrait** captioned [1897, printed 1910](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/sources/glessner_commercial_club_1910_presidents_plate.json). [1904 coat and 1903 street comparisons](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/people_match/reference_sets/gentleman_1904.json) support role dress. | Frame of spectacles, moustache roots, hat shadow, lapel and collar separation. |
| frances · [Frances Glessner, 1904](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/humans/instances/1904/hi_glessner_frances_m_1904.json) | **Own portrait**, [4 March 1892](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/sources/chm_ichi_061818_frances_glessner_conservatory_1892.json). [1902 suit and street photographs](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/people_match/reference_sets/lady_1904.json) are role comparisons. | Lid motion, chin and neck join, hat trim, skirt response to stride. |
| mary · [Mary Reynolds, 1904](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/humans/instances/1904/hi_pa1904_glessner_john_j_c1900_mary_reynolds_1904.json) | **Labelled stand-in** from [1908](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/sources/loc_cph_3b15107_ge_house_maid_ironing_1908.json), per [coverage record](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/assets/humans/web/photo_faces/historical/coverage.json). Role in 1904 is inferred from 1900. [1904 and 1905 stereographs](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/people_match/reference_sets/maid_1904.json) support front and back dress comparisons. | Cap, apron bib and ties, collar, sleeve deformation. Never score portrait fidelity to Mary. |
| patrick · [Patrick Mahoney, 1835](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/humans/instances/1835/hi_rc_mahoney_patrick_1835.json) | **Reconstructed resident**. [Mount, 1837](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/sources/met_mount_1837_the_raffle.json) and the [1837–42 set](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/people_match/reference_sets/labourer_1835.json) are later analogies from outside Chicago. | Shoulder straps, kerchief junction, arm swing, trouser folds. |
| charles · [Charles Lee, 1812](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/humans/instances/1812/hi_town_lee_charles_1812.json) | **Role reconstruction** using the [settler recipe](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/humans/recipes/settler_1812.json) and [Krimmel, 1811–13](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/sources/met_krimmel_1811_merrymaking_wayside_inn.json). The earlier asset-only test selected James Latta. Re-shoot both sides with Charles. | Waistcoat break, linen ease at seat, stance, hairline and cuff. |
| isabella · [Isabella Cooper, 1812](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/humans/instances/1812/hi_town_cooper_isabella_1812.json) | **Role reconstruction** using [Johnson, circa 1805](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/sources/met_johnson_1805_rutter_children.json) and the [child recipe](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/humans/recipes/child_girl_1812.json). Pinafore is reconstructed. | Child proportions and cadence, hem, sleeve, foot placement. Compare to age-appropriate evidence only. |
| state · [State Street, 1871](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/renderers/web/js/town-crowd-1871.js) | **Street context** from [Carbutt, circa 1868–71](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/sources/nypl_carbutt_booksellers_row_state_street_stereo.json) and [1870–75 walking dress](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/sources/met_ci_1870_1875_walking_dress.json). Crowd density and individual behaviour are modeled. | Repeated silhouettes, crowd foot travel, occlusion, promotion and continuity of hats and props. |

## Capture on the Mac

Use a complete checkout with the project's Node, Playwright and Chromium. From `chicago/4d`, set the package path once. Repeat for the candidate checkout. Each invocation writes outside Git and refuses to overwrite a stage run.

```bash
KIT="$HOME/Downloads/Chicago-4D-People"
RUN="$(mktemp -d "$HOME/People-reference-XXXXXXXX")"
echo "$RUN"
git rev-parse HEAD > "$RUN/revision.txt"
git status --short > "$RUN/worktree.txt"
OUT="$RUN/stage" node "$KIT/reference-capture.mjs"
env ROAM=before AT=835,-440 YAW=0 PITCH=-3 DETAIL=full REAL_GPU=1 QA_DESKTOP=1 SECONDS=40 SHOTS=5,15,30 OUT="$RUN/state" node tools/probe_roam_people_1871.mjs | tee "$RUN/state.log"
```

**Stage output.** Expect 108 PNGs and 108 rows in `stage/frames.jsonl`. Each row records SHA-256, stage instance, body, camera, pose time, browser, GPU and face-page status. Inspect the selected photo ID and texture availability. A fallback needs a separate label. This fixed stage exercises the body through the renderer. It does not load every town-specific override.

| Mark | Camera bearing from heading | Actor clock |
|---|---|---|
| front, oblique, side, rear | 0°, 45°, 90°, 180° | standing at 1.00 s |
| talk | 0° | talking gesture at 1.00 s, no audio |
| walk | 90° | walk at 1.25 s |

All marks use horizontal distances **1.5, 3 and 10 m from the head**, eye height 1.68 m, target 0.56 m below the head bone or 0.38 m for the child. Use 1280 × 800, 72° vertical FOV, the stage's fixed hemisphere and sun, Full detail at LOD0. Compare at native size before cropping. The stage parameters match between builds. Historical photographs have unknown lenses and exposure.

**Motion.** For example, generate a five-second 30 Hz sequence with `ROLE=mary POSE=walk DIST=3 FRAMES=150 OUT="$RUN/mary-walk" node "$KIT/reference-capture.mjs"`. Repeat for talk and walk using the role keys and distances. This is offline playback. Screen-record the actual tour separately for dialogue sync and environmental lighting. Use [adult gait tables](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/data/humans/gait/normative_gait.json) for cadence and foot timing and [1897 Chicago street film](https://www.loc.gov/item/00694183/) for posture and skirt motion only. Historical hand-cranking makes playback speed uncertain. Collect licensed modern control clips with provenance, performer consent, age group, measured speed and frame rate before closing H02. No such newly licensed clips are included here.

**Town group.** The pilot uses the [State Street test mark](https://github.com/kevinrhaas/chicago/blob/6b51c2c1a9b24c7302afb44ced33ec3bfb80a8bb/chicago/4d/tools/test_town_crowd_1871.mjs), looking north in pre-fire free roam. Check `before-desktop.json`, the screenshots and the log for a real GPU, actual camera coordinates and a zero-error summary. Movement and population may differ between runs. Record scene clock, season, weather, subject IDs and positions. Use the same visible trio for a matched pass at each distance and bearing where feasible. The probe alone cannot lock actors or force group conversations. Repeat manually or add a deterministic scene fixture for missed views. Mark missing views explicitly.

## Two-reviewer sign-off

1. Randomize baseline and candidate labels. Have each reviewer independently mark the three most visible issues per role and group. Score each from 0 (absent) through 1 (only in a crop), 2 (visible in motion) and 3 (breaks continuity at normal speed).
2. Record one row per issue with the reviewer, role key, anonymous cut, exact filename or timestamp, view, distance, issue, score, confidence, reference and suggested correction. Watch real-time playback first and 0.25× second for diagnosis.
3. Compare ranks before revealing the versions. Retain disagreements and repeat disputed views. Both reviewers must sign the agreed top issues and list unsupported claims. Link evidence to T-4288 following the board's evidence policy. Leave the ticket open for missing captures, source permissions or review.
