# E1344 — Does a glyph association transfer across a recorded space?

4 November 2026. Cycle 54 block 4. Freeze before new TRAIN passes.

The source-history and closure screen parked the optional image route.
The specific E1113, E1130 and E1274 view budgets are exhausted. E552/E554
also show why digital connectivity cannot stand in for attributed ink.
No image or archival view is needed here.

A shared glyph-transition mechanism may preserve the relative effect
of the previous glyph inside a word and across a space, even when the
overall next-glyph frequencies differ. A mechanism tied to the
recorded boundary may require separate associations. E713 measured
boundary order against whole-word shuffles. E1124 compared complete
sequence laws with different state resets and parameter ties. E1342
supplied the first glyph and tested one binary preceding cue. Here
both transition directions use identical capacity and explicit
adjustment for role-specific frequencies.

## Frozen comparison

Use E1342's admitted grouped TRAIN lines. For each noninitial word
with at least two grouped glyphs, record two transitions. SPACE is
the previous word's last glyph to the target's first glyph. INSIDE
is the target's first glyph to its second. Never connect lines.
A common stratum is target length capped at three and target line-end
status. A common row further fixes the previous glyph.

Fit only other physical-group folds. For each role and stratum,
estimate the next-glyph marginal with half counts over the fixed
E1272 alphabet. For every row with at least ten observations per
role, equalize association fitting counts by taking exactly the
smaller number from each role, ordered by ascending SHA256 of
source index and word index, with those indices as tie breakers.
Use one identical rank rule for both roles. This controls count
capacity, while residual fit-context distribution differences can
remain. The association multiplier for a possible glyph is
the matched-sample conditional probability divided by its role
marginal. Smooth the conditional with 20 pseudo-observations
distributed as that same role marginal.

Compare role-only marginal prediction, OWN using its own role's
multipliers, and TRANSFER applying the other role's multipliers to
the target role marginal. Normalize each full categorical vector.
Compare on all targets with supported training rows, before looking
at the outcome. Require 200 supported targets and 20 physical
groups in both roles of both readings. Keep all excluded targets
and identities. No unsupported-case score.

Use group-mean log-score gains per supported target, equally averaged
across groups. Resample whole groups 2,000 times with shared indices
across contrasts in a role, seeds 1344000 and 1344001 for ZL and
1344010 and 1344011 for IT, in SPACE then INSIDE order. The
distinct-association criterion requires OWN minus TRANSFER and OWN
minus marginal >.02 with positive lower ranges in all four
role-reading cases. The transferable-association criterion requires
TRANSFER minus marginal >.02 with positive lower ranges, and OWN
minus TRANSFER intervals contained in ±.02, in all four cases.
Otherwise unresolved. Directional differences are descriptive. No
physical glyph joining or independent language claim follows.

Two literal SHA history checks were unknown within index coverage.
Manually reconcile E1165, E1272, E1342 and E1343. One checksum-verified
pass per TRAIN frame per phase. No image, raw, protected, historical
or external inputs. Verify exact normalization, matched counts,
fold isolation and score replay. Local CPU, expected under 30
seconds per phase, caps 300 seconds and 16 MiB. Keep original
failures, retire unused passes, no new parameter or threshold rescue.
