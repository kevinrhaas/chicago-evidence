# T-4003 / T-4004 isolated Firebase verification

December 5, 2026. Verified on the owner's Mac with the current draft importer at `32a67a302a98390bdef38cccb58b7bb44cfe1333`. The quota grant propagated. A single creation attempt succeeded after checking the owner's visible projects.

## Live development backend

The owner controls the dedicated `chicago-places-dev-t4003` project, number `650369308307`. The Firebase console showed Spark. The Cloud Billing API returned billing disabled and an empty billing-account name. The default database is Firestore Native, Standard edition, free tier, in `us-central1`. A single web app was registered. Basic Firebase Authentication has Google and email/password enabled. The dev hostname was added to its authorized domains. Password sign-in was exercised. Google provider enablement was read back; an interactive Google OAuth login was not exercised.

The database initially had no rules release. A reviewed deny-all baseline was created and its release verified. The candidate's `checkDevRules` publisher was run first in review mode, then apply, then review. Its requests used the owner's signed-in Google client and the isolated project's quota header where required. The shared rules publisher was never invoked. The final review returned `current` and the deployed rules source SHA-256 matched the candidate: `bd7ad351e2b83c905a6ae6e9be81ec349fb132f6e8126af97e3f89ccb5505a38`.

| Development rules version | Ruleset ID in the isolated project |
|---|---|
| Verified deny-all rollback | `fc65266c-5215-4adf-99c9-99b8db320f6b` |
| Active, read back | `14971497-d5f2-4229-b8f2-b5aa17dd96eb` |

## Real identities and rules

Two disposable verified password fixtures received distinct Firebase UIDs and signed tokens for the isolated issuer and audience. The visitor joined and read their request after signing in again. Anonymous and unrelated accounts were denied access. The visitor could neither list requests nor self-approve. A temporary staff fixture approved the request by creating the Places-specific grant and deleting the request together; a grant-only write was denied. Neither legacy waitlist gained an entry. Public Place and legacy year entries were allowed, a private destination was denied, and the visitor could not list other people's visits.

## Launcher and Visitors

The actual release candidate's Places and year doors were generated locally, with local files and an isolated sign-in configuration. The browser used the project's Firebase SDK, real sign-in form and live Firebase endpoints. Public model fixture assets came from the pinned checkout. No hosted website changes were made.

- The generated launcher offered join, accepted sign-in, persisted the pending state through a reload, and exposed the staff approval action in a second account's browser. After approval and reload the first account saw the explicit offline state. No file control was available, no upload was sent, and zero requests targeted shared Firestore.
- Wine Store, Aon Lobby and the 1835 year produced the expected destination rows. A double-entry attempt counted only one new visit per public room. The fixture that used Wine Store and the year kept the same dev UID across both. No real visitor or production account participated.
- With three Place and two year fixture entries, all five had environment dev. The nine environment and surface combinations showed the expected counts. Production-filtered views were empty. Separate JSON and CSV downloads matched across all exported fields in all nine cases. A person's scoped detail showed Wine Store.
- Desktop and emulated 390 × 780 touch layouts were exercised. The final room-and-console run completed its data and export assertions but **failed its zero-page-error check**. Chromium reported one uncaught `WrongDocumentError` concerning pointer lock during room use. It persisted with a foreground desktop browser context, real click/tap and Escape before navigating. This does not establish a physical handset result or a clean renderer pass.
- The candidate starter gateway, on loopback with no CPU upstream, returned 503 for readiness, an import POST and library GET. There was no hosted conversion or model storage test. End-to-end CPU preview and private library results previously recorded were local/emulator results.

Fixture records, temporary role and accounts were removed. A separate readback found zero leftover test accounts and no Firestore collections. Final readback reconfirmed billing disabled, the dev domain and the active rules release.

## Release status

A read-only fetch of the publicly served dev sign-in configuration still identified the shared project. The rehearsal used only the isolated project and made no changes to shared Firebase or production. A hosted cutover needs reviewed dev-only routing, continuity for existing account UIDs and a decision on how authorized staff will see both environments without widening private access. No migration of people or permissions was attempted. Paid compute, Cloud Storage, and hosted import rollout were outside this setup.

[Importer and Visitors #2691](https://github.com/kevinrhaas/chicago/pull/2691) and [dependent separation #2693](https://github.com/kevinrhaas/chicago/pull/2693) remain draft. At inspection, #2691 had eight successful standard gate jobs and skipped bake/smoke/publish jobs. #2693 reported a dev merge conflict and only its report check. The integrated release has no all-green sign-off.
