# E067 - Following special prefix proposals into generated text

## Plain-language explanation

The copying program has a rule that often tries a q-like prefix after a particular word ending. Earlier we counted those attempts. We now followed each one through the program to see whether it became an actual output word.

Most attempts fail immediately because the chosen source word cannot take that prefix. In the two saved runs,162 and103 special proposals produced only20 and10 primary output words. Later trimming removed the initial q from2 and1 of those words, leaving18 and9 q-starting primary words. The rule also produced a few secondary descendants, which did not begin with q.

This explains why counting rule activations can greatly overstate how much they directly influence finished text. It does not yet explain the entire mismatch between the generator and Voynich, and it does not show how the manuscript was written. The next test will remove this one rule and measure the changes in whole generated texts.

## Scope and exact replay

This executes the deferred [E029 design](../experiments/E029_design_brief.md) under chronological experiment ID E067. The [protocol](../experiments/E067_prefix_lineage_protocol_v1.md) fixes seeds19/55, E026 source/config/runtime and observation-only event semantics. Thirty original Java source files remain unchanged in meaning. Seventeen marked inserted lines in two files log existing values; removing them reconstructs original source bytes exactly. Separate helper state contains the IDs; no GlyphGroup equality, hash, source collection or random draw was changed.

Both traced outputs, a traced repeat and a trace-disabled run match E026 raw and generated-only output hashes exactly. The repeated trace also matches exactly. Every emitted line is independently rebuilt from accepted candidate-slot events. The initial displayed seed line is excluded from generated-only analysis as before. This is immediate-call provenance; later copying ancestry is not traced.

## Complete special-proposal accounting

| Endpoint | Seed19 | Seed55 |
|---|---:|---:|
| Source iterations | 16935 | 16858 |
| Morphology calls | 15055 | 14675 |
| All prefix proposals | 5559 | 5229 |
| Special q proposals | 162 | 103 |
| Source prefix ineligible | 141 | 84 |
| Later group rejection | 0 | 1 |
| Primary space rejection | 1 | 8 |
| Primary emitted | 20 | 10 |
| Emitted primary still starts with q | 18 | 9 |
| Emitted primary changed by trimming | 2 | 1 |
| Secondary slots reaching emission loop | 1 | 4 |
| Secondary emitted | 1 | 3 |
| Secondary emitted starting with q | 0 | 0 |
| Unresolved special proposals | 0 | 0 |

The four primary terminal categories sum to162 and103 respectively. Prefix eligibility is21/162 and19/103; primary emission is20/162 (12.35%) and10/103 (9.71%). These are descriptive fractions within two deterministic runs, not population survival estimates. All600 E028 draw bins reconcile exactly, including5,559/5,229 total prefix draws and162/103 special proposals.

Each special proposal has an explicit ID linked to its morphology call and generator iteration. A successful prefix return enters a single raw slot; that slot is followed through gallows handling, optional secondary reuse, group acceptance, trimming and final output. An ineligible q proposal followed by a different successful prefix is not credited with the later word. The seed19 ledger and seed55 ledger preserve every chain. Full summaries.

## Interpretation and limits

Observation: most special proposals never become eligible prefixed candidates; later gating and available space remove more, especially in seed55. Inference: the programmed previous-ending branch has a much smaller direct output footprint than its proposal count alone suggests. This is a concrete explanation of attenuation within this implementation.

It is not a counterfactual estimate. Disabling a failed proposal may let a different prefix succeed and alter subsequent text; a rarely surviving rule can still redirect a long copying trajectory. Nor are all emitted q-words descendants of this branch: other pathways and copied history exist. No proportion of all q-words or of the E027 neighboring-edge mismatch is attributed causally here.

The two seeds, initialization, manuscript-informed generator rules and restricted-build adaptations remain the earlier limitations. Structural resemblance or a traced software mechanism does not establish a historical cipher, language, author behavior or meaning. No new native corpus analysis or holdout exposure occurred.

## Verification and preserved preparation failure

An initial preparation attempt used the wrong access-modifier anchor for addGallow and stopped before compilation or generator execution. Its partial files, source script and failure record are preserved. A documented correction changes only the anchor and fresh output version. All new results are in v2; no old result was replaced.

Twelve scientific fixtures cover rejection stages, prefix loss, secondary descendants, incomplete/tampered IDs and false lineage from later proposals. Independent raw-event reconstruction checks274,974 events, all265 special-proposal chains and21,291 emitted words. It verifies30 source files,17 reversible insertions, four exact output replays, original runtime hashes, source-supported slot behavior and all2,390 prior unique hashes. [Validation](../results/E067/v2/validation.json). Compilation and four executions took about4.08seconds combined; traces total12.53MB across three enabled runs. No GPU/Azure.

## Next step

[E068 design](../experiments/E068_design_brief.md): remove only the special previous-dy first-prefix branch, leaving the ordinary prefix distribution and already-drawn random value intact. Compare whole trajectories and the unchanged E027 metrics. Do not present new outputs as word-paired counterfactuals or tune the rule to match the manuscript.
