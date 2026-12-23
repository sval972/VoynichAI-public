# E2136 — Documented fragments against the same number of frequent substrings

## Shared representation and fitting

Use the exact E008 strict noninitial words, original roles and five
physical folds, separate transcriptions. Fit on the other four
folds. Give both dictionaries the complete typed alphabet of
singletons. For every visible width greater than one, count the
number of distinct documented E2089 fragments found in that fit.
DOC_MIN keeps those exact documented strings. FREQ_MIN selects
the same number of distinct fitting substrings of each width,
ranked by occurrence count across all fitting words, including
overlapping occurrences, breaking ties by spelling. Counts are
pooled across roles before the same role-specific transition fits.
Every fitting documented fragment must occur literally in the
eligible spelling stock. No held spelling or paths aid selection.

Apply the same fitting parse to DOC_MIN and FREQ_MIN. Prefer the
fewest fragments covering the complete word, breaking ties by
lexicographic order on the tuple of visible fragment spellings.
Retain the original source-based DOC_CANON with the documented
dictionary as a separate benchmark. The two main models have the
same number of states of each width and the same parsing and
transition rules. Actual fitted path lengths, start, stop and
continuation distributions can differ as effects of the dictionary.
Record type overlap, fitting path lengths and changed allocations.
Require at least five documented types replaced in every view and
fold before scoring. Retain deficient separation as its own fact.

Train the same original E2089 directed two-group stopped law by
role. Predict full typed words by summing every exact path in each
dictionary and normalizing with the original CAL_CLOCK role/fold
marginals over typed width and fitting familiarity. No supplied held
word width, category, segmentation, unit count or word neighbor.
DOC_CANON and TYPED2 replay the E2133 authored benchmark. Keep
CAL_CLOCK and exact repeat/novelty calibration like E2132.
Preserve raw versus budget-free score decomposition.

## Decisions and control

Co-primary DOC_MIN minus FREQ_MIN on full and realized unfamiliar
words for both witnesses. Positive results in all four plus the
same DOC_MIN gain over CAL_CLOCK select a documented dictionary
advantage. The corresponding negative results and FREQ_MIN above
CAL_CLOCK select a frequency dictionary advantage. Four equivalent
primary outcomes with both over CAL_CLOCK support frequency
sufficiency within this budget. Preserve open/mixed, ordinary
support and dictionary separation failures. No secondary result
rescues the primary. DOC_CANON versus DOC_MIN diagnoses whether
the original supplied parse adds beyond the same dictionary and
shortest-fit rule. It may change fragment widths, unlike E2135.
Both preprocessing and score effects are restricted to these laws,
without proving historical signs or writer intent.

Use E2132 support, .02-bit point and deletion rule, equal physical
groups, 2,000 paired fixed-fit draws, and the original five-point
novelty and half-point repeat criteria. Seed 2136000 plus 1000 per
view, 100 per panel and metric index. One new exact strict E008
producer and one auditor pass, after literal source-history checks
and manual reconciliation. Qualify exhaustive owned substring and
shortest split controls and both full invented routes, with 84
regressions. Independently verify all source and output receipts,
count and decision invariants. No protected, image, raw, historical
result payload or outside corpus. Cap each phase at 240 seconds,
768 MiB, 1 MiB progress and 8 MiB decoded output. Expected under
two minutes combined and under 20 MB across current native outputs.
Preserve original partials and retire unused passes after failure.
