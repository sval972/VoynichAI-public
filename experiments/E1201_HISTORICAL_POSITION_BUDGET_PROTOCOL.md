# E1201 — Does the historical positional deficit survive matched training counts?

Cycle 27 block 1. Register before implementation and new input reads.

E1200's paired historical control favored pooled glyph-pair rules in both
readings, unlike the Voynich comparison. The historical fits had more glyph
events. Test whether reducing their counts alone reverses the comparison.
This differs from E017's budget comparison at word boundaries and E1200's
abbreviation intervention. Reject a new position or shrinkage grid. Defer
new works until the already available control has a matched budget.

Use the exact E013 aligned historical archive and the respective sealed E1200
numeric result files. Per producer and auditor, take one pass through the
historical archive, one corresponding E1200 output, one E1198 IT count archive
and one E1193 IT count archive. E013 hash lookup missed the bounded index.
Manually reconcile E013, E274 and E1200 source identities and E1193/E1198
numeric provenance. New question, no replay of prior closed procedures.
No raw sources, new manuscript text, protected data, images or external input.

Keep every E1200 held-out page, paired word decision, codepoint map and original
denominator. Per-page evaluation counts are not stored in E1200, so recover
them from the same exact historical archive. Reconstruct and verify all
original historical fitting cubes and score totals before the reduction.
Per fold set the budget at each exact age 3–7 to the corresponding E1198 IT
fitting event count. Set the 8+ budget to the E1193 IT interior total less the
sum at 3–7. This matches the count available to the pooled anchor as well as
the age-specific models. Do not match context distributions or fit parameters.

Sample without replacement from each historical fitting cube at that exact
budget, with three predeclared draws. Enumerate cell occurrences in numeric
row-major order. For draw d, fold f, reading r, and age stratum index a use
PCG64 seed `1201000 + 1000*d + 100*f + 10*r + a`, all zero-based. Use
`Generator.choice(total, size=budget, replace=False)` and keep the exact
sampled index hash. Check the mapping by independent cumulative-boundary
assignment. Each reading keeps its original fitting alphabet, model laws,
prior scale and score settings. No native-to-historical symbol mapping.

Use the same historical page scores as E1200 and the same three contrasts.
Primary A is AGE_SEP minus POOLED_FULL. Average each page across draws, then
take the equal-page mean. Use 2,000 paired page draws with seed 1201000 and
report the three fixed-fit means. `DEFICIT_PERSISTS` requires A < −.005 for
each draw in both readings, and a negative upper bound for the averaged
score in both. `REVERSAL` applies the same requirements in the positive
direction. Otherwise report mixed. An insufficient exact fit budget or
failure to reconstruct the original benchmark is unassessable. Keep all
paired differences and the AGE_FULL versus AGE_SEP contrast as diagnostics.
Resampling does not capture new-edition or refit uncertainty.

A persistent deficit survives this control for event count only. A reversal
would show that this historical difference can be induced by fitting budget.
Neither result identifies the manuscript's mechanism or language. Qualify
sampling and audit replay, age-budget recovery, pairing and decision logic.
Forecast under 120 s per phase and 32 MiB output, hard caps 600 s, 192 MiB
decoded per input and 128 MiB output. Preserve partials, retire unused passes
on failure and close all consumed or retired passes without retries.
