_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1444 — Does the y/q boundary cue survive switching witnesses?

Cycle 74 block 5. Select a witness-sensitivity test. E104
and E128 established a compact boundary cue. E1342 tested
continuation past the first sign and E1429 conditioned q
counts on stripped spellings. None changed the witness supplying
the previous y while retaining the same junction and q target.
A shared manuscript cue predicts useful cross-witness
prediction. A within-witness recording interaction or different
accuracy can give an own-witness advantage when the readings
disagree. These predictions can coexist. Park the exact label
role and line-opening designs.

Use the two exact E1165 TRAIN frames and their separate identities.
Join by identical original locus, verify group, page and fold
and require equal word counts. Admit a junction only when the
preceding words agree after stripping one optional terminal y,
the following words agree after stripping one optional initial q,
and both remainders are nonempty. Do not move word indices or
resolve witness differences. Record all union loci, rejected
positions and retained y/q flags. Alignment is a conditional
local spelling match, not a claim of witness independence.

For each target witness score whether its following word starts
with q. BASE uses both remainder lengths capped at five and
following word role (second, inner, or last, with last priority).
Fit on other physical-group folds. Use the E1416 Bernoulli
half-count probability at the BASE cell, then shrink each
cue-conditioned cell with eight BASE pseudo-observations.
OWN and CROSS differ only in the witness supplying the preceding
terminal y. Both are trained against the same target witness,
on the same junctions. Report OWN minus BASE, CROSS minus BASE
and OWN minus CROSS for each target direction. No raw spelling
is used as a forecast input.

Primary support: >=400 aligned junctions in >=20 groups and
CROSS_GAIN requires CROSS minus BASE above .01 bits with
positive lower endpoint in both directions. Otherwise UNRESOLVED,
or UNASSESSABLE_SUPPORT if the gate fails. Separate discordant
analysis uses the same forecasts on junctions with differing
y flags. Require >=50 such junctions in >=12 groups and
OWN minus CROSS > .01 with positive lower endpoints in both
directions. CROSS_ADVANTAGE mirrors it. Otherwise UNRESOLVED
or UNASSESSABLE_SUPPORT. Do not infer interchangeability from
unsupported discordance. Use equal-group bits per target,
2,000 paired physical-group resamples, seeds 1444000–1444003
in target direction then full/discordant order. Use the E1416
near-zero rule. Full-subset gain can be driven by agreement.

Four exact derived TRAIN passes, E1404/E1442 history kept.
No image, raw, external, protected or annotation access.
Check same-locus linking, exact masks, normalization and fold
isolation on owned examples. Audit alternate masking,
subtracted counts, rational scoring and alternate resampling.
90 seconds per phase and 4 MiB per archive. Preserve original
failures and retire unused passes.
