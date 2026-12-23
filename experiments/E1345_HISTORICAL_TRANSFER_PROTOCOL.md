_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1345 — Does directional glyph-association transfer also occur in known writing?

4 November 2026. Cycle 54 block 5. Freeze before input passes.

E1344 found that inside-word associations hurt predictions across a
recorded space, while associations fitted across spaces help inside.
The original joint role-specific criterion remained unresolved.
E013 measured an abbreviation-related change in edge association;
E1218 measured within-word positional preference. Neither scores
transfer in both directions after controlling different marginals.

readings, folds, first-word omission and scope. Use literal Unicode
codepoints in all four readings. For every subsequent word of length
at least two, record the cross-space pair and the first within-word
pair, as in E1344. No stitching across run boundaries. Codepoints
are observation units. Use no glyph, phoneme or grapheme claim.

Fit separately by reading and physical-group fold. Derive the 18
most frequent codepoints from the pooled fitting pairs, counting
both positions and breaking ties by codepoint order. The outcome
alphabet is those 18 plus OTHER, with a half-count marginal per
role and stratum. Exclude OTHER contexts from association fitting
and scoring, while their observed outcomes still enter marginals.
A fold with fewer than 18 distinct fitting codepoints is unsupported.
Strata are target length two versus longer and target line/run end.
Use the first 24 examples per role, stratum and preceding codepoint
in the E1344 hash order over line/run index and word index. Require
24 in both roles. Equalize association sample sizes only. The role
marginals use all off-fold records. Use E1344's 20 pseudo-count
probability ratio and multiply it by the recipient marginal, with
exact renormalization. Score transfer minus marginal in both roles.

Match scoring over common cells with the same stratum and fitting
context rank band, 1–6 or 7–18. Require at least five opportunities
in each of eight role-reading combinations per cell, at least three
common cells, at least 100 targets and 15 groups per combination.
Otherwise keep support only. Weight common cells equally. Resample
physical groups 2,000 times, paired across roles and readings within
a corpus, with seeds 1345000 and 1345001. Keep group weights fixed
and renormalize per draw. Report transferred minus marginal and the
difference of corpus means in each role, giving the two correlated
readings equal weight within a corpus.

First require both Voynich space means below −.02 with upper bounds
below zero, and both Voynich inside means above .02 with lower bounds
above zero. If both Wormianus readings meet the same criterion, the
directional pattern occurs in this known-writing control. If all four
historical ranges are within ±.02, the pattern differs from this
near-zero control. Otherwise unresolved. The same result in both
manuscripts would limit specificity. A difference in one edition
does not identify a historical writing mechanism or language.

Four literal SHA history checks returned unknown within coverage.
Reconcile with E013, E1165, E1265, E1339 and E1344. Each phase uses one
checksum-verified pass per TRAIN frame and per E013 paired archive.
No raw, protected, image, annotation or external input. Check exact
normalization, rank ties, fold isolation, list/tuple source shapes,
common support and group weights. Local CPU, expected under one
minute per phase, 300-second and 32 MiB caps. Keep original failures
and retire unused passes without threshold rescue. Save numeric
aggregates and support only.
