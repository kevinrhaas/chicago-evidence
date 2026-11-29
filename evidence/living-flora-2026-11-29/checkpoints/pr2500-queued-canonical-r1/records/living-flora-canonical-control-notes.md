# Prepared canonical handoff and watcher

These external helpers have been syntax-checked only. None has been imported/executed for an actual PR, network request, lease, ref, index, runtime or Native process. They do not edit/commit/check out application source. The current R5 Native run remains on its frozen source.

Files:

- `living_flora_canonical_handoff.py`: prepare a guarded intent, persist ready/draft tool attempts/results, and release only the saved own lap using exact-OID CAS before one scoped workflow POST.
- `living_flora_canonical_watch.py`: observe actual head/refs/run/job records, restore draft, reconcile the actual scoped run using its complete original job log, wait for its end, and take a normal free own lap without `--force`.
- `living_flora_canonical_control.mjs`: functions.exec orchestration using the available GitHub ready/draft/job-log tools and the two Python helpers. This is not a Node runtime program; `node --check` is used only for syntax.
- `living-flora-canonical-control-options.example.json`: external configuration example. It contains no actual PR/run/head claim.

The workflow is the project's `chicago-4d-pr-lap.yml`, dispatched on `ref:"dev"` with `inputs.only:String(actualPR)`. No old PR, run ID or head is hardcoded. The original process merges/derives/pushes without local Native; complete fresh CI on its final output is still required. The completed R5 Native is exclusively the before-manual-commit proof for its actual manual tree.

## Preconditions and operation

Root first completes actual R5 Native, creates its sole manual commit, passes current-manual-head original preflight, pushes a draft PR, takes/saves the exact own lap, and writes the ordinary current source/state records. The source loader rechecks the actual complete manual qualification, original caps/readers/base, chronology, tree and bytes. `prepare` also verifies a complete passed preflight receipt/log bound to that same head/tree.

Copy the example to `living-flora-canonical-control-options.json` only when those concrete records exist. Select **new** request/evidence/snapshot paths. Run the MJS source through functions.exec only when the parent authorizes the actual handoff. Python commands require `--execute`; importing is inert. There is no permission prompt or default execution.

`prepare` and `begin-ready` independently require the actual PR to be draft, open, not merged/held/auto-merge-armed, on the exact old head/branch, with a fresh live exact own marker, and **`mergeable:false` / `mergeable_state:"dirty"`**. Raw PR/ref/marker reads are retained. A clean/unknown old head refuses automatically, leaving draft and ownership intact. The safer normal alternative is to qualify the actual current Dev/head composition while holding the lap, or prepare a separately reviewed integration branch; do not expose a mergeable old head to merge-ready just to run the lap.

The ready mutation uses the purpose-built GitHub tool. Its complete normalized result is retained, and dispatch reads fresh actual REST/refs again instead of trusting the tool result. The requested Dev workflow/script bytes must match the protocol reviewed in the frozen checkout. After potentially slow metadata reads, one more exact old-head/dirty/own-lease guard runs immediately before release.

The release command is exactly:

```text
git push --porcelain --force-with-lease=<own-lap-ref>:<saved-own-oid> origin :<own-lap-ref>
```

It never invokes the project's unconditional `lap --release`. The exact command/result and marker-absence refs are saved. Then the external intent records `post_attempted:true` before the only managed-route workflow POST. A timeout/HTTP failure is retained as uncertain; no automatic retry is permitted. An existing intent is observed/reconciled, never prepared/dispatched again. Resume with `resume_only:true` in the same external configuration.

The watcher protects a changed head by requesting draft before run/log discovery. It also drafts an exposed old head that ceases to be demonstrably dirty. Controller failures after readiness attempt the same protective draft transition and preserve the error. This may make a queued canonical run stop without a push; it does not permit a second uncertain POST.

Timing discovers only an **unbound candidate** workflow run. Even a sole new Dev dispatch is not treated as ours merely because it appeared after the POST. Before actual reconciliation or lease reacquisition, the completed original job transcript must uniquely show the canonical shell command group, `LAP_ONLY` equal to this PR, and exactly the actual PR/branch header. Multiple candidates, wrong scope or changed run attempts stop for reconciliation while keeping the PR drafted. The helper never invents a missing run or guesses another dispatch's scope.

After the scoped actual run has ended, the PR is still draft on the exact observed new head, and the marker is absent, the watcher calls normal `ticket.mjs lap <actualPR> --by <saved-owner>` with no force. A different marker blocks acquisition; it is never deleted or stolen. Raw take/status/ref/PR records and actual marker identity/holder are retained. The external state updates to that actual remote head/new own lease and records actual renewal/expiry bounds. This does not update the application checkout or final source pin.

Original job-log text is preserved without trimming, through bounded Unicode-safe capture chunks. The complete tool wrapper and direct job/run REST metadata are also retained. The parser accepts one unambiguous actual content string from structured content or recognized text payloads; unavailable/ambiguous log content refuses. A source certificate cannot substitute a summary or a green run badge.

## Immutable control proof and source certificate

`finalize` requires `control_complete:true`, `outcome:"head_changed_reclaimed"`, proven run scope, actual run end, every original job log, current exact draft/own marker and unchanged retained hashes. It writes a **new immutable** completed-control JSON snapshot at `completed_snapshot`; never bind the still-mutating request file as proof. Failed/no-head-change runs may be protected/reclaimed but cannot produce a completed canonical refresh snapshot.

The finalized snapshot exposes actual `from_head/from_tree`, manual identities, last dirty guard bindings, one exact release, one normal new take, actual run/attempt/checkout, original job records/logs, protocol source bytes, all observed head/ref/draft states and final own lease. Certificate-facing bindings project to `{path,sha256}`; the complete raw artifact index retains additional capture metadata. The snapshot explicitly claims no canonical topology, local Native on the bot head, final release or merge.

Build and verify the separate certificate using `living_flora_canonical_refresh.verify` and [the proof interface](living-flora-canonical-proof-interface.md). It checks real Git edges/content and actual workflow/job/push witnesses. The control snapshot supplies `links[].handoff_record`; `latest_run`, `job_logs` and `protocol_sources` supply its actual run/job/log/protocol bindings.

Protocol workflow/script bytes are retained at the actual workflow checkout. Driver sources bind the actual merged Dev D, and derivation sources bind actual output Hout, with the exact required paths/refs in that interface. Those additional immutable Git/source bindings must be collected from actual objects after the real push; no expected future tree is substituted. A merge plus one derived commit is distinct from a direct merge; the pure verifier decides the supported actual topology.

Final source `base` remains the original manual policy baseline. Actual integrated Dev D is separate in `canonical_refresh.base`/the certificate. Manual and final gate counts come independently from the actual corresponding `check.sh` bytes; the old 1475 count is never applied to a different final source.

No helper has run, no passing snapshot/certificate exists, and none of these preparation notes establishes final qualification.
