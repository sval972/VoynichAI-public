_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1683 — Does exact or edited reuse of earlier words improve joint prediction?

## Bounded candidate decision

1. Select a proper page-history process. E1620 supplies all other
   lines on the page, including later words. E1670 uses only
   static off-fold donors and E1672 misses recurrence and near
   neighbors when drawing independently. E1681 supplies lexical
   membership for its sharing comparison. E1411 contrasts matched
   neighboring donor positions. This study gives exact reuse and
   one-edit reuse the same earlier word history, with membership
   unobserved, and tests the same process in generation. Exact
   reuse increases repeated spellings. Edited reuse can produce
   a new form near a recorded precursor.
2. Park another matched pair coupling after E1682's nonpass.
3. Park a fresh source or image panel under existing eligibility
   and scope limits. E024 and E1574 motivate page-memory questions
   without supplying a complete implementation or new source scope.

## Exact scope and complete laws

Use pinned E008 strict derived TRAIN once per phase. Bounded
SHA history UNKNOWN, reconciled against E008, E1588, E1620 and
E1670–73. Preserve both witnesses and reconstruct the exact
3,047/7,704 admitted positions and 816/1,850 off-fold novel
occurrences from E1670. Keep original source offsets and line
gaps. No actual first manuscript word, prior result payload,

Supply only role, length, literal endpoints and page layout.
Use original source-line offset and retained position as the
fixed bookkeeping order within a page. Q is the frozen E1670
SPLICE mixture trained outside the query physical fold. The
earlier same-page history includes only admitted positions with
the same length and endpoints, across roles. Let n be the
number of earlier occurrences. No current or later word can
enter this history before its probability is charged.

- STATIC always draws from Q.
- COPY uses Q with probability 7/(7+n) and copies a uniformly
  chosen earlier occurrence with probability n/(7+n).
- EDIT uses the same weights and same occurrence choice but
  changes one interior sign uniformly to a different ASCII
  sign. Empty histories reduce exactly to Q.

Both proposals are normalized. The weights give one eighth
memory after one occurrence and are fixed, with no tuning.
Generate full sequences using each model's generated earlier
words rather than actual query histories.

## Frozen score and joint panel

Require 300 words with nonempty history in 20 groups in each
view. Retain all admitted words in the complete likelihood.
Report ALL and exact novel strata, where novel is absence from
off-fold stock and from the earlier admitted page history.
Require 50 such novel words across 12 groups in each view.
Use 2,000 paired group draws at 1683000 plus twice view index
plus cohort index. A winner must beat both rivals by >.02 bits
with positive lower endpoints in both cohorts and views.
Negative group counts use a fixed 1e-10 sign floor.

Run the E1672 joint diagnostic panel without changing its
scope or margins: off-fold novelty, physical-group repeated
occurrences, original lag-one and lag-two one-edit rates and
their difference. Generate 49 replicates per law and view
with seed 1683100 + 10000*view_index + 100*law_index + replicate.
A full pass requires all observed rates in the replicate
envelope and within five per 1,000 of its mean, both views.
Keep score and panel decisions separate. No historical order,
manuscript-wide generation, language or meaning claim.

Qualify independent exact history probability, original offset
and gap controls, normalization, recursive generation with no
target leakage, full-size owned gzip and retained complete audit.
Expected under two minutes per phase. Hard caps 180 s, 512 MiB,
16 MiB final and 4 MiB progress. Preserve failures and retire
unused passes. No retry, strength, cohort or source expansion.
