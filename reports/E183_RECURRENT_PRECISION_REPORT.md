_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E183 — Frozen recurrent endpoint precision diagnosis

2026-10-03. A numerical diagnostic, not a reader improvement or decipherment. The original E177 1e-10 gate remains failed and its original validation remains absent.

## Findings

The completed E177 endpoint was held fixed. Production matrix arithmetic and an independently coded scalar forward calculation were compared on all 1,088 FIT/generated-background matrices. Five matrices exceed the original absolute emission tolerance. No matrix changes any frame argmax or collapsed greedy transcript; all original production greedy transcripts reproduce. This does not certify beam search rankings or all complete-sequence probabilities.

| Arm | Matrices | Original gate failures | Maximum emission difference | Maximum hidden difference | Changed greedy transcripts |
|---|---:|---:|---:|---:|---:|
| paired_coarse | 272 | 0 | 7.794653811288e-12 | 4.564293387688e-12 | 0 |
| mispaired_coarse | 272 | 4 | 4.392784802576e-09 | 4.707757184086e-09 | 0 |
| paired_fine | 272 | 0 | 3.355538069627e-12 | 2.502803519988e-12 | 0 |
| mispaired_fine | 272 | 1 | 9.318750215925e-10 | 5.458257179569e-10 | 0 |

The fixed selection rule takes each arm's first tolerance failure, or its first matrix if none fail. The two paired selections are FIT line fit01:000; the mismatched selections are generated backgrounds. These four cases are diagnostic selections, not an unbiased error-rate sample.

| Arm | Selected matrix | 75/100-digit maximum difference | Vector vs 100-digit | Scalar vs 100-digit | Greedy agrees in both |
|---|---:|---:|---:|---:|---|
| paired_coarse | 0 | 2.5584399411562836922439060422E-71 | 1.320721310094e-12 | 1.803002191991e-13 | True |
| mispaired_coarse | 493 | 2.4580800038384224760950619486604E-68 | 1.817094918977e-09 | 2.110088104246e-09 | True |
| paired_fine | 544 | 6.57678637252496307461961330E-73 | 2.797762022055e-14 | 4.440892098501e-15 | True |
| mispaired_fine | 1047 | 4.3847231330943415235742356459669E-68 | 4.113965168528e-09 | 3.182090146936e-09 | True |

All four 75/100-digit agreement predictions pass at the unchanged 1e-30 threshold. Both float implementations remain close to the high-precision result and retain the same selected greedy choices. This supports accumulated floating-point sensitivity as an explanation for the small discrepancy in these selected cases. It is an inference rather than a proof that every model computation is harmless, or an excuse to replace the original tolerance. In particular, the reader's failed accuracy/refusal predicates remain failed.

## Preservation and independent verification


The independent verifier reconstructs all1,088saved matrices and both directional hidden states bit-exactly. It checks four selections/eight decimal records using110-digit, reverse-ordered sums and a separately expressed tanh, at original75/100-digit equation-residual bounds1e-60/1e-70. It also checks21scientific fixtures, original greedy correspondence, all summaries, prefix/amendment hashes and earlier seals. Both new execution guards report no storage events. Diagnostic verification PASS is distinct from the original failed E177 gate.

No new corpus/source, model fitting, CAL/FINAL/native validation/test exposure, GPU or Azure resource. No translation, language-family, natural-page refusal or algorithm novelty claim.

## Plain-language explanation

**Question.** The new practice reader failed a very strict arithmetic check. Was it calculating something different, or could small rounding differences explain the failure?

**Approach.** We kept the trained reader unchanged, recalculated its outputs two different ways, and checked selected cases with much more precise numbers. We also preserved the work interrupted by the retired disk.

**Findings.** The calculations differ by tiny amounts. Five cases fail the original numerical limit, but none changes the simple character choices. The much more precise calculations agree closely. The reader still makes many recognition errors; this check has not improved it.

**Limits.** We examined only four cases at high precision. Stable simple choices do not prove that every longer candidate answer has the same probability. We have kept the original failure rather than declaring it passed.

**Next step.** Finish the separate TRAIN word-to-page allocation comparison. Any further reader audit or training change needs its own registered test; we should not train on exposed CAL examples to make this result look better.

[Protocol](../experiments/E183_recurrent_precision_protocol_v1.md), [execution amendment](../experiments/E183_execution_amendment_v2.md), [validation](../results/E183/v2/validation.json), original failed audit, decimal comparisons.
