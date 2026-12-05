# T-4003 / T-4004 follow-up, December 5

The staged tree is `dccaeb8f090d77b0945917ccd7abf26d1c08fb47` on draft importer base `32a67a302a98390bdef38cccb58b7bb44cfe1333`. [Exact rehearsal patch](https://github.com/kevinrhaas/chicago-evidence/blob/665d03755664ce7a33ebdfa69a95d4c07122f8b1/evidence/t4003-places-import-2026-12-04/fixture-routing-pointer-lock.patch).

## Pointer lock

Native Chromium on Linux reproduced the uncaught WrongDocumentError on a removed room canvas before the change. The Three.js helper never returns the DOM promise. The desktop backend now awaits the native request, handles a denial, and skips a disconnected canvas. Successful lock state still comes from the existing browser events. The unit regression rejected with WrongDocumentError before the change, then passed alongside the retry and keyboard ownership tests. The same native Chromium case reported zero uncaught errors after the change.

The earlier Mac room-and-console test failed its zero-page-error assertion. The same generated launcher from the draft, with the fixed source, passed against live isolated Firebase. A foreground desktop click and an emulated 390 × 780 touch tap entered Aon Lobby and Wine Store. The historical 1835 year also recorded correctly. Chromium reported zero page errors, zero shared Firestore requests and zero unexpected POSTs. These were temporary browser profiles on the Mac. A physical handset was not tested.

## Identity and console

Two loopback Firebase Authentication emulators used different demo projects and three simulated Google provider identities. Two canonical UID/provider-subject reservations retained their UIDs across both projects, including repeat sign-in and enrollment. Independent first sign-in allocated a different UID. The fixture preflight rejected UID, email or provider-subject collisions, leaving the conflicting account intact. The test accepts only two distinct loopback addresses. It is not a production enrollment tool.

A separate pair of disposable password accounts signed in to a canonical emulator on the Mac. Each received a source-generated UID. Only those fixture UIDs were pre-enrolled in the live isolated Spark project, with separate passwords. Independent live Firebase sessions returned both expected UIDs and the isolated project issuer and audience. The locally generated preview sign-in module pinned the isolated web app. Public/shared accounts, provider credentials, grants and visitor profiles were not read or migrated. Live Google OAuth and Microsoft sign-in were not tested.

Through the actual generated launcher the visitor joined, signed in, and reloaded its pending status. Another account could not read that request as an ordinary visitor. A temporary staff grant enabled atomic approval. The approved visitor saw the offline state with no upload control. Private destination data and visitor-wide lists were refused to the visitor. Independent Dev/Prod/All and Years/Places/All filters each produced the expected counts and exact CSV/JSON field parity. Person detail was scoped. All five test entries were dev records. A readback found zero remaining fixture accounts and no Firestore collections after cleanup. The nine combinations were tested within the isolated project. A cross-project production staff aggregate has not been deployed or verified.

## Existing compute and storage

Read-only inspection of the Cloud Play project found one Cloud Run service in us-central1 and no Compute Engine instances in the project. The ready starter revision `chicago-stream-starter-00012-7sf` had one CPU, 256 MiB of memory, zero volumes or mounts, and no configured private CPU origin. The source's AWS path starts temporary GPU machines. Its presence does not authorize persistent private storage or compute spend. The project-local Linux worker and private SQLite library support a no-cost test rehearsal. No approved always-on private worker and durable library were identified for a hosted service.

The smallest hosting decision is to name an existing always-on Linux host and private persistent volume that may hold scans and receive a dev-only route from the starter, or keep hosted import disabled. The read-only public dev config still pointed to the shared Firebase project. Nothing was deployed to either launcher. Both application PRs stayed draft. This receipt records focused checks on the staged tree, not an integrated release sign-off.
