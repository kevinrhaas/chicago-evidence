# Canonical certificate builder — prepared only

`living_flora_build_canonical_certificate.py` is a new inert external helper. Only its Python AST syntax has been checked. It has not been imported or executed, and no Git/PR/workflow/source/evidence action has run.

The callable is `build(config_path, *, work='/workspace/work', repo='/workspace/work/living-flora')`. A later explicit CLI invocation uses `--config <actual configuration file>`. Import alone performs no reads or actions beyond defining functions.

The helper reads existing immutable Git objects with lazy fetching disabled, plus retained actual evidence. It never fetches, checks out, stages, commits, dispatches, regenerates, changes refs/index, updates a source pin, or writes into an application/evidence checkout. All writes go to one **new direct child of `/workspace/work`** named `living-flora-canonical-certificate-<unique revision>`. Existing directories and files are refused, preserving earlier attempts.

## Input configuration

The actual configuration is a JSON object with:

| Field | Value |
| --- | --- |
| `schema` | literal `living-flora-canonical-certificate-build/v1` |
| `source_pin` | `{path,sha256}` for the actual **pre-refresh** source pin; use its retained immutable copy if `living-flora-final-source.json` has since changed |
| `manual_commit_receipt` | bound actual receipt, matching the pre-refresh pin's receipt path/hash |
| `control_snapshot` | bound actual immutable snapshot from the controlled watcher's successful `finalize` |
| `artifact_dir` | new direct-workspace directory with the required unique prefix |
| `prior_certificate` | optional bound prior actual certificate, explicitly supplied when refreshing an already-certified canonical head |

Bindings may retain richer inert metadata, but must contain exact `path` and SHA-256. Input paths must resolve to actual files within `/workspace/work`. Invalid/missing configuration or bad initial input hashes refuse before creating an artifact directory.

The pre-refresh pin must bind the actual control `from_head/from_tree`, PR and branch, actual source file hashes/absences and its own independently parsed gate counts. Its original `base` must remain the manual commit's actual single parent. The actual complete pre-manual Native qualification and every Native-source byte are checked against that manual Git object. The full before-manual raw-log proof still remains the independent source loader's responsibility.

For a second canonical refresh, the explicit prior certificate must match the pre-refresh source pin's actual certificate path/hash and canonical-base descriptor. The helper calls the pure verifier on that prior certificate through the exact control `from_head`, then carries only its verified ordered actual links. An arbitrary descendant, unverified prior source chain, or omitted prior certificate refuses.

## Derived actual certificate

The helper derives Hout from `reclaimed_head/observed_new_head`; it derives D and topology from actual Git parents. Accepted proposals are the same as the pure verifier: direct regenerated `Lap[H,D]`, clean merge `M[H,D]` without another delta, or that exact M followed by one derive commit `C[M]`. Unknown topology refuses. No PR/head/base/run is hardcoded or inferred from a draft plan.

It selects the finalized control's actual completed scoped run, unique original `lap` job and complete raw transcript. It retains required actual workflow/script bytes again in the new artifact folder, checking them against both existing Git objects and the original control protocol capture. It also retains every required actual driver/attribute and derivation source byte. The pure verifier's specifically reviewed protocol/manifest pins still apply; changed automation is a review, never an automatic allowance.

The actual Native-owned set must exactly equal the actual manual-base→manual-head Git delta. Actual final-vs-D paths are then inspected:

- Owned functional overlaps/changed bytes produce a pending plan with hashes and focused manual/final patches. Shared liberty JSON/prose/count rows and bounded append/prepend prose go through the pure verifier's exact preservation rules.
- The sole explicit functional composition proposal is the root-reviewed `flora.js` daylight-listener disposal from dbdd on actual manual0a6f/base8b2. All four whole-file hashes and the exact reviewed patch are pinned in the verifier. The builder proposes only those exact B/H/D/F inputs; the pure verifier additionally requires literal commutation and clean standard read-only Git three-way reproduction of the actual entire output. A new input/output or any other functional overlap remains pending.
- An extra output is proposed as derived only when the **reviewed exact manifest** owns that exact path, its actual original gate verifier exists, its mode is unchanged and it is not `hand_authored:true`.
- Gzip extras are proposed as equivalent only after exact decompressed-byte comparison. XLSX extras require the same sheet names/order, dimensions, cell values and formulas through the existing reader.
- Added/deleted/mode-changed or otherwise unclassified extras refuse for explicit review. No unknown path is silently added to an allowlist.

The helper writes `candidate-certificate-unqualified.json`, then calls the unchanged pure `verify()` on those actual witnesses. **Only after that verifier succeeds** does it write `canonical-certificate.json`. It also retains the actual source-transition verification output and `build-plan.json`. Before success it rehashes both copied and originally supplied inputs/configuration to reject changes during the build.

All input/config bytes are preserved under the new artifact `inputs/` folder. The successful certificate binds those immutable copies, so subsequently writing the new final-source pin does not invalidate the pre-refresh pin witness. The copied prior certificate's own historical witness paths remain bound to their original immutable artifacts. Keep the entire artifact folder and existing referenced control/run/job/log/source dependencies.

## Results and boundaries

`build()` returns `{complete,pending_review,plan:{path,sha256},certificate,issues,head,tree,integration_base,release_qualification_claimed:false}`. CLI exits `0` only after actual pure source proof and successful immutable output; a refused proof or classification writes a concrete pending plan and exits `3`. The plan contains actual source/count/topology observations and focused review patches where available. Missing Git objects refuse; the builder never fetches them on its own.

The result is a **canonical source-transition proof only**. It does not claim a local Native pass on the automation head, final CI, preflight, smoke, performance, visual, merge, settlement or served-Dev success. The manual Native count stays at its actual manual tree; final counts come independently from actual Hout. Actual D is `integration_base` / certificate `base`; final-source `p.base` stays the original manual policy baseline.

After a successful actual build, root can set the final pin's certificate path/SHA and `canonical_refresh:{base:<actual D>}`, then let the independent source loader prove the actual final checkout/index/bytes. The original-current-head preflight adapter and all fresh final-head release qualifications remain separate. The builder never edits that pin or the checkout itself.

Prepared verifier/adapter schema details are in `living-flora-canonical-proof-interface.md`. Initial builder revision and SHA are preserved in `living-flora-canonical-helper-revisions/builder-initial-syntax-only/`. The preparation receipt is syntax/static evidence only; it is not a passing actual certificate.
