# E1392 — Do within-word repetition patterns distinguish Currier cohorts?

Cycle 64 block 2. Freeze before reading derived TRAIN frames and metadata.

## Bounded decision

1. Select exact within-word equality patterns at fixed length and line role.
   A common conditional word law recoded by a bijection preserves all such
   patterns. A cohort-specific repetition or arrangement law can benefit from
   the Currier annotation on excluded groups even with glyph names hidden.
2. Park a larger glyph mapping search. E1391's limited mapping failed to
   transfer. A larger search need not test a broader structural necessity.
3. Park a new physical or semantic anchor without an independent binding.

E1155/E1156 use word lengths, which are supplied here. E1317 predicts actual
spellings at supplied length, and E376 uses equality patterns for dictionary
constraints rather than estimating a cohort-conditioned pattern distribution.
This comparison estimates the predictive value of a representation-invariant
observable. It does not infer a language or the origin of a cohort difference.

## Frozen models

Use E1165 strict TRAIN frames and E1142 unanimous A/B annotations. Keep all
identity records and folds. Classify the original word positions as FIRST,
SECOND, INTERIOR or LAST, giving SECOND priority. Analyze literal EVA and,
separately, the existing E1182 greedy grouped units. Keep the original literal
words in the literal analysis. Omit unsupported grouped words only from the
grouped analysis, recording their original indices. Unknown or mixed groups
remain unscored. The two analyses may have different coverage and measure a
bijection of their own declared units.

Replace units by first-occurrence ranks, for example abaca becomes 01020.
Supply the exact represented length and original line role to every rival.
Fit counts outside the query fold, with no query group in either model.
POOL uses combined A/B counts plus one unit of a normalized base law. The
base is the equality pattern of independent draws from the fixed unit
alphabet. For length n and k distinct ranks, the base probability of one
pattern is the falling factorial (V)_k divided by V^n. CLASS adds 20 units
of POOL probability to its own cohort counts and normalizes. No fitted
weights. Score the same outcomes under both models. Only score length-role
cells with at least 20 fitting words from each cohort. Keep all exclusions.

Require at least 300 scored words, eight groups and four folds per cohort
in each view and representation before computing any effects. Otherwise
report support only. Score CLASS minus POOL in bits per word, weighting
physical groups equally. Use 2,000 paired group resamples with seeds
1392000/1 for literal and 1392002/3 for grouped, in witness order. Literal
separation requires both literal means >.02 and lower bounds >0. Grouped
robustness requires the same rule for grouped units. Report both decisions
and the four cell estimates. Decompose each gain into the number of distinct
ranks and the exact pattern conditional on that number. The base law for
k distinct ranks multiplies one-pattern mass by the Stirling count S(n,k).
These are diagnostics with exact score accounting. Report descriptive
cohort-specific means. No change to the unit or support rules after scoring.

## Verification and scope

One pass each on the two exact E1165 frames and the E1142 derived annotation
file per phase, six total. Reconcile line identities, verify alternate
canonical pattern extraction and fold-count reconstruction, and check exact
likelihood arithmetic and the score partition. Source-free fixtures enumerate
a small alphabet, verify normalization and demonstrate invariance and a
planted cohort difference. Preserve source identities, counts and numeric
group outcomes without spellings. Cap at 90 seconds per phase and 4 MiB
decoded per input/output. Preserve failures and retire unused passes. No raw,
protected, external, image or old verifier access.
