# E197 — Same-parameter horizontal context and generated-shape learning

2026-10-04. Adaptive source-free engineering qualification; all probes reused from E186/E190.

## Frozen question and comparison

Can both horizontal-context configurations learn simple opaque shapes with fixed width/gap coverage and refuse white backgrounds? Four arms cross near/wide horizontal context and always-wide/mixed training geometry. Both architectures have7,696parameters and identical seed190003 initial tensors, outputstride2 and height32. Near sees a seven-column span; wide sees fifteen through dilations(1,2,4). Sparse support and padding change too, so this tests the named configurations. Shapes have opaque classes2–5; they have no assigned sounds or manuscript meaning.

All202E190generated rows are retained:24FITwide/24FITvariable/64wideprobes/64variableprobes/13white/13noise. Training uses300rounds/14,400updates per arm/57,600total and matched white examples, with fixed original/variable alternation in mixed arms. GPUfloat32 operations use CPUdoubleCTC and explicit feasibility, unchanged Adam.001/clip5. No historical or heldout corpus was used, and no language model/beam decoder was added.

## Every endpoint role

| Arm | Role | Lines | Reference labels | Errors | CER % | Exact lines | Empty decodes |
|---|---|---:|---:|---:|---:|---:|---:|
| near_wide | FIT | 24 | 52 | 0 | 0.000000 | 24 | 0 |
| near_wide | FIT_variable | 24 | 52 | 13 | 25.000000 | 14 | 2 |
| near_wide | PROBE_wide | 64 | 192 | 0 | 0.000000 | 64 | 0 |
| near_wide | PROBE_variable | 64 | 192 | 48 | 25.000000 | 27 | 1 |
| near_wide | EMPTY_white | 13 | 0 | 0 | N/A | 13 | 13 |
| near_wide | EMPTY_noise8 | 13 | 0 | 0 | N/A | 13 | 13 |
| near_mixed | FIT | 24 | 52 | 0 | 0.000000 | 24 | 0 |
| near_mixed | FIT_variable | 24 | 52 | 0 | 0.000000 | 24 | 0 |
| near_mixed | PROBE_wide | 64 | 192 | 0 | 0.000000 | 64 | 0 |
| near_mixed | PROBE_variable | 64 | 192 | 0 | 0.000000 | 64 | 0 |
| near_mixed | EMPTY_white | 13 | 0 | 0 | N/A | 13 | 13 |
| near_mixed | EMPTY_noise8 | 13 | 0 | 0 | N/A | 13 | 13 |
| wide_wide | FIT | 24 | 52 | 0 | 0.000000 | 24 | 0 |
| wide_wide | FIT_variable | 24 | 52 | 4 | 7.692308 | 20 | 0 |
| wide_wide | PROBE_wide | 64 | 192 | 0 | 0.000000 | 64 | 0 |
| wide_wide | PROBE_variable | 64 | 192 | 17 | 8.854167 | 48 | 0 |
| wide_wide | EMPTY_white | 13 | 0 | 0 | N/A | 13 | 13 |
| wide_wide | EMPTY_noise8 | 13 | 0 | 0 | N/A | 13 | 13 |
| wide_mixed | FIT | 24 | 52 | 0 | 0.000000 | 24 | 0 |
| wide_mixed | FIT_variable | 24 | 52 | 0 | 0.000000 | 24 | 0 |
| wide_mixed | PROBE_wide | 64 | 192 | 0 | 0.000000 | 64 | 0 |
| wide_mixed | PROBE_variable | 64 | 192 | 0 | 0.000000 | 64 | 0 |
| wide_mixed | EMPTY_white | 13 | 0 | 0 | N/A | 13 | 13 |
| wide_mixed | EMPTY_noise8 | 13 | 0 | 0 | N/A | 13 | 13 |

Primary BOTHmixed-context readiness: **PASS**. This requires both24/24FITgeometries exact, each64line probe having at most9errors/192labels, and all13white backgrounds empty in each mixed-context arm. Secondary BOTHcontext geometry improvement: **PASS**; each mixed arm must have at least10fewer variable-probe errors than its own always-wide control. Noise outcomes are retained above, not omitted from the endpoint inventory.

The earlier near mixed pixel reader was already perfect on this adaptive probe. A context improvement over that zero is not predicted. This experiment qualifies learnability for a historical comparison; it does not measure unseen handwriting or isolate a general benefit of greater context.

## Verification and scope

All41scientific fixtures pass. Independent generation reconstructs all202rasters/targets and scalarfeatures; separate NumPy seed generation avoids the production constructor. Every57,600update,16fullstates and808emissions agree bit-exactly with separately orchestrated functionalTorch/Adam replay. All1,616independent explicitCTCgraphprobabilities agree within1e-10. Additionally all28,800near updates/16near states/404near emissions reproduce the old E190pixel arms exactly. Torch primitive operations/Adam are shared; E196's directNumPy and finite-direction checks provide bounded mathematical independence, not an independent third autograd library. Guarded training and replay completed without new storage faults. NoAzure/newsource/native/CAL/FINAL exposure occurred.

Generated probes and known-script practice differ sharply. Correct shape learning cannot certify historical glyph labels, paper-background refusal, generalization or a decipherment. E191source-fit/refusal and E174transport failures remain preserved. A historical context comparison needs a separate preregistration; success here does not authorize choosing an architecture on exposed CAL.

## Plain-language explanation

**Question.** Can the reader that looks farther sideways still learn simple shapes and cope with changes in their width and spacing?

**Approach.** We trained four versions on the same invented symbols: two context settings, each with either one geometry or alternating geometries. We kept the number of parameters, starting values, learning budget and scoring rules fixed, and retained every result.

**Findings.** Both context settings learn every fitted and probe shape correctly when training includes width variation. With training restricted to wide shapes, the wider reader makes17errors on compressed probes, compared with48for the near reader; it still misses the readiness target. All white and low-noise examples stay empty. The original near result repeats exactly.

**Limits.** These are deliberately simple shapes that were already used during development. They are neither unfamiliar historical handwriting nor Voynich text. Passing is an engineering prerequisite, not a translation breakthrough.

**Next step.** If the primary readiness and numerical audit pass, register the historical practice comparison of near/wide readers with correct-label and wrong-label controls. Keep unseen data closed and continue separate language/mechanism tests.

[Protocol](../experiments/E197_context_learning_protocol_v1.md), full scores, [validation](../results/E197/v1/validation.json), [numeric qualification](E196_CONTEXT_NUMERICAL_REPORT.md).
