# E1109 — The q/y association survives exact remaining-word matching

26 October 2026. Independent source/recurrence audit PASS. Frozen conditional
criterion **NEIGHBOR_OR2_SUPPORTED**. This is an adaptive TRAIN constraint on a
composition-only string-decoration law, not a decipherment or historical prefix.

## Plain-language explanation

**Question.** Perhaps words starting with q simply belong to a different
vocabulary, and that vocabulary happens to occur after words ending in y.
Does the association remain when the rest of the word is exactly the same?

**Approach.** Remove one leading q when present and match the remaining spelling,
page and line-position role. Keep the number of q forms in every matched set.
Compare free placement of those q forms with a fixed rule that doubles their
odds after y. Reassigning q preserves all word endings, so the neighboring y
observations stay intact. No word meaning or sound is assumed.

**Finding.** The association remains. There are about43extra y→q cases in ZL
and133in IT beyond the matched composition-only expectation. The fixed
neighbor-sensitive rule is favored in both transcriptions. Symbol-convention
alternatives yield the same conditional result and add no independent evidence.

**Why it matters.** A model that assigns leading q from the remaining word,
page and line role alone misses a measured dependency. A viable model needs
some additional context or another explanation of that dependency.

**Limitations.** These are reused training pages and an explicit conditional
exchangeability model. Syntax, line-level composition, copying, spelling rules
or other production constraints can all violate it. A q/non-q pair need not
have the same meaning. The test does not prove that q is an optional linguistic
prefix, that the odds are historically two, or that the writing is semantic.
Novelty and new confirmation remain unresolved.

**Next step.** Test the local-decoration model's separate joint prediction:
after preserving exact bases, page/role and the observed y→q counts, are q forms
still unusually concentrated in particular lines? That distinguishes an
independent local choice from an additional persistent line-level state.

## Prospective mechanism comparison

[Protocol](../experiments/E1109_Q_PREFIX_PROTOCOL.md). WORD_ONLY exchanges q
labels within exact page × stripped-base × role strata. NEIGHBOR_OR2 doubles
the odds after the preceding y, retaining identical stratum q totals. Both
models condition on supplied bases, boundaries, layout and totals. Neither is
a full text generator. Roles SECOND/INTERIOR/LAST are fixed before counting.
No target length is supplied because inserting q changes that length.

For Nslots, Ypreceding-y slots and Kq forms, the count Aof y→q has weight
choose(Y,A)choose(N−Y,K−A) under WORD_ONLY. The alternative multiplies by2^A
and renormalizes; every normalizer is charged. E037's qualified integer
fixed-margin engine is reused with explicitly mapped table labels, without
altering E037 or reopening the r/m terminal-form branch.

| Witness (EVA and STA same conditional result) | All boundaries | Variable occurrences / strata / physical groups | Observed y→q | Matched expectation | Excess | log2 likelihood ratio OR2/WORD_ONLY |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| ZL | 5000 | 420 / 94 / 16 | 728 | 685.159295 | 42.840705 | 33.943611 |
| IT | 12676 | 1598 / 273 / 26 | 1600 | 1467.221130 | 132.778870 | 102.495824 |

All3932ZL/8787IToccupied strata remain in the analysis, including deterministic
ones. No empty-base case occurs. Variable rows are only8.4%ZL/about12.6%IT of
all boundaries. Largest group's share of variable occurrences is22.62%/15.08%;
the result is not 5000or12676independent tests. Group excesses are positive
in14ZL/22ITgroups, negative in0ZL/4IT; other groups have zero excess. Allgroup
contributions remain saved, including negative IT results.

Exact upper conditional tails are4.52284e-18ZL/4.01473e-47IT. Holm adjustment
over allfourpredeclared views gives9.04568e-18/1.60589e-46respectively; both
copies of each representation's result remain in the correction. These are
finite probabilities under the **specified conditional reference**, not
calibrated discovery p-values after adaptive TRAIN reuse or probabilities that
a linguistic mechanism is correct. Identical EVA/STA conditional tables do not
multiply the evidence. One deterministic IT raw cell changes under STA while
all variable tables and inferential outcomes agree.

The fixed OR2 criterion passes in allfourviews. This does not estimate the
best effect size or establish adequacy of OR2 for other features. Full exact
mass functions, fractions, normalizers, group contributions and raw2x2 tables
are in summary and the compact stratum ledgers.

## Verification and preserved failure

The first pre-scoring source-free run had3errors: the new adapter passed
serialized string numerators/denominators to Fraction's two-argument constructor.
Original code/tests and the failure note are preserved under
logs/E1109/qualification_failure/. Converting receipt strings to integers fixes
the adapter; original E037 math, protocol, choices and source are unchanged.
No manuscript scoring occurred before this correction and successful freeze.

Twenty scientific tests pass, including all small margins against exhaustive
label assignments, recurrence agreement, full normalization/convolution/mean,
tilted likelihood, deterministic/empty cases, exact-one-prefix stripping,
role/barrier/end preservation and composition-versus-neighbor controls.
The independent auditor reconstructs35352occurrence identities and25438strata
across the four related views. A separate qualified hypergeometric recurrence
and rational convolution verify all1132global mass points, exact tails,
likelihood ratios and every group distribution, without production imports.
[Audit](../results/E1109/v1/audit.json) passes. Original input/code hashes hold.

Production6.45seconds/audit5.47seconds, CPU only. All artifacts remain local;
no source retrieval, raw/protected corpus, image, split change, installation,
cloud, researcher contact, publication or usage reset. Fixed OR2/base/page/role
grid CLOSED. This is useful mechanism discrimination at the conditional law's
scope; it does not yet meet the project's intermediate-breakthrough standard.
