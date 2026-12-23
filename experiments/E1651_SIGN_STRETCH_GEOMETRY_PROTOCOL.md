# E1651 — Predict separated i/e stretches with their geometry supplied

## Scope and projection

Use the pinned E008 strict derived TRAIN archive once per
phase. The checksum lookup is UNKNOWN. E008, E1621,
E1633 and E1647 document lineage and previous use.
Keep witnesses, original line identities and group folds
separate. Omit actual word one. No previous output
payload, raw, protected, image or outside access.

A stretch is a maximal contiguous nonempty substring of
i/e signs. Retain its location and length, both immediate
non-i/e flanks or boundary sentinels, and the word role.
Classify all words by no stretch, one uniform stretch,
multiple uniform stretches only, or a heterogeneous
stretch. A heterogeneous stretch already contains both
signs. Preserve those contributions to the observed rate
separately. The scored cohort uses words with at least
two stretches and all stretches uniform. The target is
the complete vector of unknown i/e labels on those
stretches. All three models get the same geometry and
flanks and none gets any target labels.

## Matched probabilities

Fit all homogeneous stretches from words without a
heterogeneous stretch outside the query's physical fold,
including single-stretch words. Estimate p for i rather
than e. Use a global Beta(1,1) estimate, then add four
global pseudo-events to each exact length and role cell.
Add eight of that estimate to the exact two-flank cell.
All marginal probabilities are positive and below one.

RESET draws each label independently. SHARED uses a
common uniform coordinate, with i selected below each
position's p. ALTERNATE uses the same rule on odd
stretches and selects i above 1-p on even stretches.
Each coupled model combines seven eighths of its common
coordinate law with one eighth of RESET. This preserves
every per-stretch marginal and all positive mask
probabilities. Use exact interval intersection. For any
dependence at fixed marginals the sharp minimum
probability of a mixed mask is max(p)-min(p), attained
by the pure common coordinate law.

## Frozen decisions and resources

Report exact geometry counts before scores. Require at
least 40 eligible words in 10 physical groups per view,
and at least eight observed mixed and eight observed
uniform masks in at least five groups each. If either
view misses, retain only support and geometry without
scores. Otherwise compute equal-group complete-mask log
probability and the expected mixed rate on eligible
words, with 2,000 fixed draws at 1651000 plus view index.
A winner requires >.02 bits per word and a paired lower
endpoint above 1e-10 over both rivals in both views.
Report a novel masked skeleton subset descriptively.

Report expected BOTH on the full conditional geometry
by including the fixed heterogeneous cases. On eligible
words require predicted mixed rate within five percentage
points in both views for rate adequacy. Separately flag
the sharp lower bound above observed only if the point
gap exceeds five percentage points and the group lower
endpoint exceeds 1e-10 in both views. This supplies actual
geometry and heterogeneous status, so it is a conditional
test of sign choices, not a full spelling generator.

Qualify exact mask normalization, matched per-stretch
marginals, sharp lower and alternating controls, independent
stretch projection and interval calculations, actual gzip
JSON Lines, support refusal and complete audit retention.
Expected under 30 s each. Caps 180 s, 512 MiB, 16 MiB
final and 4 MiB progress. Two exact TRAIN passes. Preserve
failures and retire unused passes. No retry, new cell
or source expansion. No physical segmentation or meaning.
