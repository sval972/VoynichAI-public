# E1326 — Cross fitted laws and transcriptions at shared line locations

4 November 2026. Cycle 51 block 1. Prospective TRAIN comparison.

## Candidate decision

E1325 found that detailed continuation beats detailed onset in IT. ZL
left the difference unresolved. That comparison changed the eligible
lines, recorded spellings and fitted laws together. The selected study
matches physical line locations and crosses both frozen law families
with both original observations. A continuation gain that follows IT
observations under both fitted families supports an observation-linked
difference. A gain that follows the IT-fitted laws under both observations
supports a fitted-law difference. Both influences, interactions and
insufficient support are possible. If the diagonal difference shrinks
when eligible lines are matched, coverage is a candidate explanation.

E1167 matched 679 loci in 43 groups for a length-surrogate accounting.
E1253 documented strict unmatched q-switch cases. Neither crossed
fitted laws and observations for a normalized spelling model. E1152
compared split/join predictions in TRAIN, a different representation
question. Two lower-priority alternatives are a new stopping-versus-glyph
model inside words, which would leave the witness difference unexplained,
and validation transport, which would incur exposure without isolating
that difference. Keep both deferred.

## Admission and scoring

Validate the original two E1165 TRAIN frames, with expected 682/1,575
lines and 43/45 groups. Match unique literal `(page, locus)` keys.
Shared matches must have identical group and excluded-fold assignments.
No fuzzy match, merge, resegmentation or imputation. Require at least 100
shared lines and ten shared groups. Preserve identity lists for both sides
of matches and for all unmatched entries, and record the numbers of shared
lines whose tail spelling, count and length vectors agree. Complete this
support check before score interpretation.

Use only E1325's exact onset and continuation hybrids, the original
E1151 parameter bundle and phase-specific E1323 TRAIN weights. For each
fit and each observation, use that observation's original K, tail lengths
and spellings. Keep the first word entirely latent. Require all query
groups excluded from the corresponding fit, including crossed queries.
Integrate one shared class per group and take the ratio after integration.
Evaluate complete native diagonal frames for parity with E1325's original
onset-minus-continuation means within 1e-8. Also compute the native diagonals
and the matched four cells in bits per line. Every matched cell uses the
same line count per physical group. Its sign is CONTINUATION minus ONSET.

## Frozen contrast and interpretation

Let A/B be ZL-fitted laws scoring ZL/IT observations on shared lines, and
C/D be IT-fitted laws scoring ZL/IT observations. Compare observed-witness
effects B−A and D−C, and fitted-witness effects C−A and D−B. Equal physical
groups, paired PCG64 resampling (2,000 draws, seed 1326000), linear central
95% intervals. The signed margin is .15 bits per shared line. An
observation-linked result needs both observation effects above .15 with
positive lower limits and both fit ranges within ±.15. The fit-linked result
uses the reverse roles. If both axes pass the positive criterion, classify
both. Otherwise retain uncertainty. Negative effects are reported without
relabeling them as the predicted direction.

Report also their axis averages, the interaction D−C−B+A and the diagonal
D−A, which equals the sum of the two axis averages. The native diagonal
difference minus the matched diagonal difference is descriptive coverage
and group-reweighting accounting. It does not impute unknown readings for
unmatched lines. No witness is treated as an independent manuscript or
as ground truth, and these fitted laws cannot identify causal effects.

## Exposure and limits

Five SHA histories are unknown within bounded index coverage. Manual
reconciliation uses E1151/E1165, E1323/E1325 and the E1167 prior match.
Each phase reads the bundle, its matching E1323 numeric archive and both
TRAIN frames once. No raw or protected material, images, network, old
payload replay, or new fit. Keep both witnesses separate. Log exclusive
phase and source markers, preserve failures, and retire unused passes.
Retain numeric group scores and location/identity metadata only.

Local CPU, expected two to five minutes per phase with a 480-second cap
and 32 MiB output cap per phase. Validate on owned data, independently
reconstruct the matching sets and audit the frozen probability paths.
