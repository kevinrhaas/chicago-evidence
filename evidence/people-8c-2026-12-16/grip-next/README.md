# H21 mounted rider pickup and release

This CPU experiment leaves the checkout unchanged. H20 and H21 remain open. Keep this separate from the earlier held-only prototype, H26 measurements and any proposed merge.

## Reproduce

Use Node 22.24 and Python 3 with assertions enabled. Check the archive from the grip-next folder. Run the fixture from the Chicago checkout at 04a82cd10. Set GRIP to the absolute path of the grip-next folder.

```sh
(cd "$GRIP" && shasum -a 256 -c SHA256SUMS)
cd chicago/4d
sh "$GRIP/run.sh"
```

The archive contains the summary and reproduction code. The script regenerates per-sample records locally in a new replay directory.

Both runners instrument tools/test_riding.mjs in memory. They check the mounted update order in riding.js. The horse, saddle targets, tack tube, skinned rider assets and mounted pose solver come from the checkout. The actor is the horse rider, even when the source asset normally drives a carriage. No walking action layer runs in this path. The 47 stock fixture entries include two repeated sidesaddle asset and tack labels. The verifier distinguishes repeated entries and requires every frame and both sides in each interval.

## What moved

motion.mjs evaluates two seconds including both endpoints at 60 Hz. After solving the nominal seated pose, it routes the four-sided reins along the outside of the little finger and across the palm. It then uses independent wrist targets and the mounted arm solver to approach the nominal supports from 68 mm away, leaving 3 mm for closure. Finger rotations blend with a leading thumb and a 5° little-finger turn that preserves the knuckle location. The rider goes from standing horse to walk and back while holding both reins.

| Frames | Action |
|---|---|
| 0–20 | Approach with open hands |
| 20–38 | Close onto supports |
| 38–82 | Hold through changes of pace |
| 82–100 | Reopen |
| 100–120 | Withdraw both wrists |

run.mjs substitutes this cycle for the stock pose loop. check.mjs separately runs the native 741 assertions at the default detail level with closed hands over all four paces. Both shell variants passed. The four-pace probe sampled 3,008 hand poses, with 384 surface checks at phase zero. All fingers reset to their initial rotations on cleanup. This experiment does not animate the last step from open fingers back to bind.

## Findings

| Measurement per level | LOD1 | LOD2 |
|---|---:|---:|
| Wrist samples, 19 assets | 11,374 | 11,374 |
| Surface samples, including separate hidden skin checks | 11,616 | 11,616 |
| Maximum wrist step and turn per frame | 8.946 mm, 1.602° | 8.946 mm, 1.602° |
| Minimum inward palm dot | 0.8785 | 0.8785 |
| 7,776 samples during contact, p95 gap | 3.804 mm | 3.629 mm |
| Maximum contact gap | 4.131 mm, Mary Flynn right | 4.041 mm, lady_1812 right |
| Entire cycle p95, including deliberate withdrawal | 78.055 mm | 78.327 mm |
| Maximum nearest-finger gap during hold | 1.711 mm | 1.945 mm |
| Strict hand-to-own-strap crossings | 0 | 0 |
| Adjacent finger, thumb-to-palm or tip-to-palm positives after fit | 0 | 0 |

All 19 assets had measurable left and right palms. None exceeded 10 mm during contact, frames 20–100. Both skin palms for every asset are outside 10 mm on frames 0–16 and 104–120. Charles’s visible gloves are outside on 0–15 and 105–120. Open fingers may still be more than 10 mm away on frames 20–33 and 87–100. summary.json lists measurements per asset, side and surface. The all-frame p95 exceeds 10 mm. The test verifies proximity to a supported rein during planned contact only.

The fixture estimates the nearest surface gap at nine points on the terminal segment centerline minus 5.5 mm. That circle encloses the four-sided mesh. The lowest approximate finger gap is −0.950 mm, even though the triangle test found no strict strap crossings. A nearest-point test does not measure socket error, force, sliding or a secure grasp. Dominant-bone groups omit ambiguous faces from some checks. Grazes, between-frame motion, opposite straps, other clothing and horse clearance are outside this probe.

## Charles’s eight positives

In the held test, both hands across four paces showed neighboring finger crossings on the original white cotton glove mesh. With the same new motion and the unmodified shell, the denser test found them in all 242 hand frames at both detail levels, including fully open hands. They occur between middle and ring, and ring and little fingers. The skin and strap tests stayed clear. This implicates the glove web fit.

glove.mjs experiments on a private opaque glove geometry copy. It eases the two crowded webs in bind space and relieves the inner crease. It keeps the original weights, indices and finger roots. Both sides passed the existing coverGlovedHandsSteps closure and underlying-skin culling check on a separate clone. The probe also measured the uncropped underlying skin. The corrected shell cleared all eight held positives and all 242 adjacent-finger cases per level.

A broader self-intersection check still finds folds on the same glove. Strict non-neighbor triangle pair counts summed across hand frames fell from 29,022 to 3,988 at LOD1 and from 14,672 to 1,252 at LOD2. Up to 38 and 12 pairs remain in a single hand frame. Every remaining pair also crossed in the same frame on the unmodified shell. No reversed bind faces were detected, but maximum shifts reached 5.95 and 8.41 mm. Minimum normal dots of 0.038 and 0.199 warrant visual review. An asset-side web and crease repair should precede integration.

## Boundaries

The reins follow synthetic nominal seat supports while the hands move independently. Actual loose leather pickup, tension, automatic handoff, dismount, custom glove fits, body variants, LOD0 and LOD3, browser appearance, 120 Hz Metal timing and the full project gate remain unverified. No H26 leg or clothing measurements were changed. Recheck with live sockets and H20 pose coverage before considering integration.

The original-* logs use the unmodified glove with this new motion. final-* uses the adjusted glove. bare-* covers the other riders. wrist-* is an independent replay for the inward orientation and wrist motion comparison. held-control and held-final are the four-pace tests.
