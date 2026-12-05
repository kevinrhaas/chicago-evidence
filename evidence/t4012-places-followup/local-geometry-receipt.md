# T-4012 private scan geometry

The [official T-4012 claim](https://github.com/kevinrhaas/chicago-tickets/commit/5db8769f444cbec87d0ab5377458181113873771) covers this follow-up. Its local branch is `steward/t4012-private-geometry-review`, based on the private import and Visitors candidate `46a71cc9345d46dde665cf037048b5a9f7947660`. The [staged application and test patch](working-93508a698609.patch) has SHA-256 `93508a6986091933871db949b6ded4e147815096293a6d74d2e0b454b79f2963`.

## Private workflow

The local launcher and Cloud Play starter used a loopback Firestore emulator and fixture identities. A dedicated invitation and verified owner UID guard the review, approval, jobs and derivative reads. The measured geometry worker runs on CPU. Candidate boundaries identify detached geometry. A human selects source faces, splits, combines, labels and explicitly approves a derived revision. The source archive and textured original remain in the private library. Scanned, Tidied, Emptied and Restored read the owned source, shell and selected pieces.

Both desktop Chromium and an emulated 390 × 780 phone exercised the real import and review UI. The authored fixture contained 17 triangles and five original textures. Tests exercised ownership, split/combine/rename, approval, stale and invalid plans, protected faces, cancellation, a deliberately failed revision and a byte-identical successful retry. Blender 4.3.2 independently compared all 17 triangles in world space, per-corner UVs and embedded image hashes after reopening the shell and pieces. A second independent readback retained a rotated, translated and scaled parent, the original material definitions and source attribution. The emulator also passed the dedicated grant checks and the integrated Visitors flow in the first complete run.

## Representative scan

The Wine Store archive downloaded from the project's approved pinned URL had SHA-256 `faa9f97fdcf33cac60fe050a7cce5eb00d127598923b065501a791f497e54929`. It contains 486,545 source triangles. The local excerpt preparation classified connectivity across the entire scan and selected one complete 96-face detached component and 2,309 nearby context faces. It retained the original positions, UVs and two source JPEGs. Review approved only the component verified against the full scan. Blender independently matched all 2,405 triangles, their per-corner UVs and original texture hashes after reassembling the derivatives. The component's semantic identity remains unconfirmed.

The [local preparation script](prepare-wine-excerpt.py) expects the approved Wine Store ZIP next to it. Full-sized archives exceed the local private import limits. The original Aon attachment was unavailable. Only the preparation code and receipt are included here. Hosted trial and dev/production rollout remain pending dev isolation and project gates.
