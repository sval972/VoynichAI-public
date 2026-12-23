# E1626 — Does word-piece bundling account for local repetition?

## Fixed input and exact rivals

Use only the exact E008 derived TRAIN conversion and saved spans,
once per phase. Reconcile its bounded checksum history miss through
E008, E1588 and E1613–24. The decision packet was written using TRAIN
before opening any E1625 payload. No E1625 outcome or artifact enters
the study. Keep both strict witnesses separate. Omit the first actual
word and preserve each retained word and exact saved span identity.
No old payload, raw, protected, image or external access.

Within each line form cells with identical ordered literal span
length vector, retained FIRST/BODY/LAST role and leading-q/trailing-y
flags. BUNDLE uniformly permutes whole labeled word occurrences
within a cell. SPLIT independently permutes each labeled piece
position within the same cell. The two laws preserve exactly the
same piece-position multisets and full slot scaffolds. First and last
retained words are in singleton roles. The split law can change
which piece combinations exist as full words, while the bundle law
keeps the entire observed line word inventory. Generated words
need not re-encode into the original grouped piece boundaries.

Compare all within-line pairs of positions with identical span
length vectors, and separately the adjacent subset. Different
q/y flags may prevent exact equality but do not remove a pair.
This compares the same literal lengths and boundaries between
corresponding pieces. Each event is exact literal repetition or
exactly one literal substitution. No edits of length or spacing.
On all pairs BUNDLE preserves the original statistic exactly.
On adjacent pairs it also tests placement beyond line inventory.

## Exact probabilities and frozen decisions

For each pair, count donor indices without replacement if the
slots share a cell and independently otherwise. BUNDLE measures
whole-word Hamming distance directly. SPLIT gets the probabilities
of zero and one difference per piece from the same donor laws.
Independence across pieces gives the exact probabilities of zero
and one difference across the whole word. All calculations use
rational counts. Preserve exact line expectations, identities,
and no-pair/immobile dispositions.

For each event and channel, support is a difference between
BUNDLE and SPLIT probabilities. Require 100 such pairs in
15 groups in the all-pairs channel, and 60 in 12 groups for
the adjacent channel, in both witnesses. Include every eligible
pair in the denominator, including fixed pairs. If one cohort
misses the gate retain the other supported comparisons, with no
joint choice for that channel. The all-pairs count isolates the
inventory mechanism. Adjacent comparisons are reported separately.

Use equal-group differences per 1,000 eligible pairs and 2,000
paired whole-group resamples at 1626000 plus 100 times view index,
ten times channel index and event index. A positive bundling
decision needs BUNDLE−SPLIT greater than two and a lower endpoint
above 1e-10 in both witnesses. Apply the symmetric rule for a
decrease. Otherwise unresolved. Preserve the original−BUNDLE
comparisons and every supported event without substitution for
the other metric. A conditional covariance effect is not a
production law or evidence of meaning.

Verify the joint and independent probabilities against exhaustive
labeled column permutations, exact all-pair invariance, independent
Hamming counts, support refusal, actual gzip JSON Lines and
complete candidate saving. Expected under a minute per phase.
Hard caps 180 s, 512 MiB, 16 MiB final and 4 MiB progress.
Preserve original failures and retire unused passes. No retry,
retuned gate or source expansion.
