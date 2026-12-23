_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1631 — Predict width vectors from matched earlier positions

## Exact source and information budget

Use only the pinned E008 strict derived TRAIN conversion and saved
spans once per phase. The bounded checksum miss is reconciled
through E008, E1569 and E1613–30. Keep strict witnesses, conversion
identities and all original retained tails separately. Omit actual
manuscript word one. No older result payload, protected output,

For each retained word with two earlier BODY words on its line,
take the immediately preceding word and the one two places back.
Admit only if both donors have exactly the same literal length,
grouped count and leading-q/trailing-y flags. Give all forecasts
the target role, literal length, grouped count and the same two
target flags. Give every forecast the matched donor shape. A
target with only one positive-integer width composition has no
uncertainty and remains an excluded disposition. Predict the
complete ordered expansion width vector, with no supplied word,
piece letters or width vector for the query.

## Matched forecasts

Fit off-fold on all admitted target and donor triples. Every
positive ordered composition of target literal length into its
grouped count has positive mass under the uniform base. Smooth
the target shape and role table with four uniform pseudo-events,
then the additional matched-donor-shape table with eight
target-shape pseudo-events. This gives BASE.

Build one additional table conditioned on a donor width vector.
Each fitting target contributes once with its near vector and
once with its remote vector, even when the two match. Smooth with
eight BASE pseudo-events. NEAR and REMOTE apply exactly the same
table to different observed vectors. Consequently the models use
the same fitted capacities and available counts. A local carry
predicts an immediate advantage. Line-wide variation can favor
either vector or neither, so require a gain over BASE as well.

## Frozen support and interpretation

Require at least 100 admitted queries with different near and
remote vectors in 15 groups and 40 fitting-unfamiliar queries in
10 groups per view. A fitting-unfamiliar word has a literal
spelling absent in the entire other-fold retained vocabulary.
On support score every admitted query and the unfamiliar subset,
including same-vector queries. Otherwise no effect or fit.
Use equal-group correct-vector log2 gains, 2,000 paired draws
at 1631000 plus ten times view index and cohort index. Favor
NEAR only if it beats REMOTE and BASE by more than .02 bits and
positive lower endpoint above 1e-10 in both views and both
cohorts. Apply the symmetric decision for REMOTE. Preserve the
three contrasts if unresolved. These are typed width patterns
and recorded positions. A win cannot establish physical glyphs,
historical writing order, language or a translation.

Verify normalization over complete owned composition menus,
the shared donor-table contrast, off-fold novelty, support
refusal, actual gzip JSON Lines and full audit candidate saving.
Expected under a minute per phase, hard caps 180 s, 512 MiB,
16 MiB final and 4 MiB progress. Preserve first failures and
retire unused passes. No retry, weaker gate or source expansion.
