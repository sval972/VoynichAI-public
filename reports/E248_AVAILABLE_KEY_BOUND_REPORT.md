# E248 — Safer, tighter bounds account for all used key targets

2026-10-04. All eight mathematical gates pass. The new relaxation respects targets consumed anywhere in a partial key, while preserving an upper bound on every compatible full-key score. It also correctly restricts supplied-length paths: a complete key's bound equals its attained restricted score. Narrow/capped searches can still miss global optima; no practical pruning or speed gain has yet been measured.

## Change and safety

The E239relaxation fixes local assignments but allows unknown roles to reuse targets consumed by assignments outside that factor. That is safe but loose. E248allows locally unknown roles to choose only globally unused targets, preserving equality and injectivity. Different factors can still choose incompatible completions, so the bound is not an exact best completion or probability.

Unrestricted graphs retain the old qualified sum/max topology. Supplied-length graphs propagate only legal(h,L)states to their declared final lengths. Old PartialChannelKeyBound.search must not be used with the supplied-length subclass: its unrestricted full-key bound is not an attained restricted score. The new adapter has that equality and accepts only the two explicitly qualified graph types; arbitrary subclasses are rejected.

## Complete tiny audit

We retained all2070E229abcinstances and all21780E245length vectors, including impossible and empty lengths:23,850graph variants. Every variant receives all34partial injective maps. The independent oracle enumerates all6compatible whole keys for each local factor, whereas production enumerates only available targets for unknown local roles.

All **128overlapping fixtures**, **810,900literal partial-bound records**, **1,039,584positive literal path checks**, **2,289,600compatible-completion objective checks**, **3,005,100refinement objective checks**, and **286,200complete-key objective checks** agree exactly. Every bound is at least each compatible completion, never increases upon refinement, and never exceeds the old local relaxation on the same allowed path set.

Strictly tighter mass/best bounds occur respectively17,092/12,254times among70,380unrestrictedpartial records and24,060/18,848times among740,520supplied-lengthpartial records. Many records are zero, full keys or unchanged, and share original toy queries. These are exact diagnostic counts, not independent samples or an empirical success probability.

## Search limits

All24,840layered search traces are independently reconstructed, including attained lower bounds, discarded/frontier upper bounds and cap stops. Every full-width/cap64search is globally score-certified. Results below have2070queries perrow; a global gap means its final attained score is below the exhaustive maximum. Uncertified-global means it attained that maximum but its honest bound does not certify it.

| Graph | Objective | Width /cap | Certified | Global gaps | Uncertified despite global score |
|---|---|---:|---:|---:|---:|
| unrestricted | total_mass | 6 /64 | 2070 | 0 | 0 |
| unrestricted | total_mass | 1 /64 | 1459 | 140 | 471 |
| unrestricted | total_mass | 6 /1 | 1194 | 667 | 209 |
| unrestricted | best_path_product | 6 /64 | 2070 | 0 | 0 |
| unrestricted | best_path_product | 1 /64 | 1613 | 162 | 295 |
| unrestricted | best_path_product | 6 /1 | 1218 | 680 | 172 |
| supplied_length | total_mass | 6 /64 | 2070 | 0 | 0 |
| supplied_length | total_mass | 1 /64 | 1552 | 135 | 383 |
| supplied_length | total_mass | 6 /1 | 1194 | 665 | 211 |
| supplied_length | best_path_product | 6 /64 | 2070 | 0 | 0 |
| supplied_length | best_path_product | 1 /64 | 1652 | 142 | 276 |
| supplied_length | best_path_product | 6 /1 | 1218 | 689 | 163 |

The combined narrow width1controls still have579global gaps:302unrestricted and277supplied-length. Cap1queries can stop before assigning a layer. A certificate concerns only the chosen graph objective. It does not establish lexically smallest optimum, unique key, most probable whole plaintext, historical cipher or meaning. E247's path-versus-string and symmetry limits remain separate.

## Preservation and resources

The original prequalification fixture setup referenced a nonexistent graph.bookattribute, causing13setup errors. The exact failing fixture source/log are preserved; switching to the pinned literal BOOK corrected the fixture before registration. The bound kernel was unchanged by that correction.

All old source/code/seals remain exact. Guarded primary119.13s/audit158.54s, no physical storage events. No corpus/native/CAL/FINAL/public confirmation, GPU, Azure, reset, publication or contact. Independent expected values import neither the new bound nor compiled graph implementations.

## Next step

Register a paired pruning comparison on the exact E240legacy-score candidate universe and baselines. Count safe rejected candidates and bound computation time; do not infer an end-to-end speedup from skipped candidates alone. Do not substitute normalized scores, different baselines or length constraints into that comparison. E249broader key recovery and E251native failure diagnosis continue separately.

## Plain-language explanation

**Question.** Can we rule out bad key guesses more accurately without accidentally ruling out a good one?

**Approach.** When a letter has already been assigned, we prevent another unassigned letter from using its target. We checked every small possible key, partial guess and text-length case against a separate calculation.

**Findings.** The new bound is safe and often tighter. It handles known text lengths correctly. Searches that keep too few guesses can still fail.

**Limitations.** A safe bound is not a translation and may cost more computation than it saves. These checks use tiny artificial examples.

**Next step.** Measure how many practice-key candidates it actually removes and what the calculation costs.

[Protocol](../experiments/E248_available_key_bound_protocol_v1.md), [full qualification](../results/E248/v1/summary.json), [audit](../results/E248/v1/validation.json).
