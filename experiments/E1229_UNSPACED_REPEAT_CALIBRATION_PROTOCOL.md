# E1229 proposal — Can hidden cuts account for recorded adjacent repeats?

Cycle 32 block 3. This proposal opens no input. Freeze identities, code
and checks before executing. The [decision packet](20261104_CYCLE32_UNSPACED_REPEAT_DECISION.md)
reviews E1206 and E1209–E1211. E1228 verified the fully unspaced
likelihood under the common opening and count laws.

## Target and comparison

Use both unchanged E1228 models, including their common first-word
law, shared Gamma–shifted Poisson counts, exact off-leaf fits, fixed
grouped alphabet and age cap. Both models observe all unspaced lines
of a leaf and receive no actual cut or count. Keep the original at-
least-three-word cohort and exclusions. For each candidate line mask
count all adjacent equal tail-word pairs. A pair involving the first
word is outside the target. An equal run of three tail words gives
two pairs. A tail pair must be identical in grouped glyphs and may
begin or end at any compatible cut.

Sum the masses of all paths carrying each eligible pair and divide
by the unrestricted probability. Average over the count posterior
conditioned on the whole unspaced leaf. The result is the posterior
expected number of adjacent repeats per line. Compare it with the
recorded number of repeats computed only for scoring. Verify the
observed totals of 49 ZL and 110 IT against E1206.

Primary: the equal-physical-group mean observed minus expected
repeat count per line under AGE_SEP, paired 2,000 group draws with
seeds 1229000 and 1229001. Require means above .02 and both lower
bounds above zero for PERSISTENT_DEFICIT. Require both ranges inside
[-.01, .01] for CALIBRATED_REPEAT_TOTAL. Otherwise UNRESOLVED.
These fixed scales separate a material remaining gap from practical
equivalence, with an unresolved middle. Report POOLED_FULL residuals,
AGE_SEP minus POOLED_FULL absolute per-group residual, and observed
and expected totals as diagnostics without additional verdicts.

Calibrated totals would show that this statistic is recoverable when
the glyphs are supplied under this model. They would leave E1206's
generation deficit intact. A persistent deficit would show that the
same local law misallocates boundary mass even with the complete
glyph stream. Neither outcome identifies the historical source of
repetition, settles exact segmentation or supports a reading.

## Qualification and scope

Use E1228 prefix and suffix recurrences. For the producer, augment
prefix propagation with a repeat-weighted moment. At a possible
pair start, add a contribution for a fixed-length pair of identical
segments using the unweighted prefix mass. Propagate prior pair
contributions through ordinary segments. For the audit, sum each
compatible pair's contribution from separately constructed prefix
and suffix masses and the two segment probabilities. Include exact
count support in both. Check the unrestricted evidence and recorded
first-cut diagnostic against the E1228 archive before interpreting
repeat scores. Check against explicit enumeration, including no
repeats, overlaps, an equal first/tail pair that does not count,
cap-limited words, and a leaf with several hidden counts.

One exact pass per view and phase on the E1165 derived TRAIN frames
and sealed E1193, E1198, E1205 and E1228 numeric outputs. Verify exact
input identities, roles and exposure history before registration.
No external input, raw text, images, protected text, fit or reopening
of old scopes. Preserve original partials and close unused passes if
a phase fails. Freeze the resource forecast, caps and output identities
with the completed implementation before opening the study.

Both exact frame hash searches returned UNKNOWN_IN_INDEX_COVERAGE.
Manual reconciliation identifies the reused E1165 TRAIN frames
through E1182, E1205, E1206 and E1228. The E1228 producer and auditor
receipts identify the corresponding numeric outputs and closed prior
passes. The current registration grants only its own exact phase
passes. Forecast under 150 seconds and 32 MiB output per phase, with
600 seconds and 128 MiB caps.
