# E1979 - Noninitial line dispersion at fixed page, word count and role stocks

## Question

E1978 shows a same-page advantage for forecasting noninitial
word width against a recorded Currier match. Would exchangeable
widths from each page and word-count stock reproduce the
dispersion of observed line totals? A line budget with
compensation predicts lower dispersion. Shared line-level
width preference predicts higher dispersion. Either direction
can falsify the particular exchangeability reference.

E1163 compares the second width with word count. E1361
reorders intact line totals. E1865 compares final and penultimate
assignments on a no-tie set, including a held forecast, with
the rest of each line held intact. It finds final compensation
but no reliable forecast or final-specific advantage. This
study reassigns all noninitial widths, keeps ties and measures
the direction of total change at fixed roles. E1128 scores
fitted line stopping priors. E1146 did not reach a physical
measurement. No fitted budget, physical measurement or forecast
arm is added here.

## Frozen input

Strict typed E008 TRAIN only, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Use one producer and one auditor pass. The literal history
lookup returned UNKNOWN_IN_INDEX_COVERAGE. Manual reconciliation
links E008's conversion and E1937/E1976's same noninitial subset,
as confirmed in E1978. Their completed exact analysis passes
remain closed. This is a distinct prospective TRAIN test with
no new raw, protected, historical, image, other witness or
archived result payload access.

Drop the literal first word from every eligible line. The admitted
witness shapes are 682/1,575 lines and 5,000/12,676 remaining
slots. Width counts EVA codepoints. Match exact page and original
word count K inside a physical group. Original interior positions
have K-2 slots per line and the last position has one slot.
Uniform independent reassignments of labeled widths use only
the corresponding interior or last stock of that stratum.
Keep tied widths and every stratum's identity and group.
Record singleton and constant-expectation dispositions.

## Exact expectation and test

For n lines within a stratum, present total width L_i excludes
the first word. Use centered squared total dispersion
O = sum(L_i^2) - (sum(L_i))^2/n. For one role with k slots per
line, N=nk, population variance v and N>=2, the null contribution
is n*k*(N-k)*v/(N-1). Omitted roles and singleton strata contribute
zero. Sum independent roles and retain exact rational arithmetic.
The audit separately computes the pairwise centered O and uses
the first and second falling-factorial moments of the uncentered
sum under draws without replacement.

Sum O and expected E within each physical group. The unit-level
contrast is (O-E)/E over E>0. Support needs at least 100 sampled
lines from positive-expectation strata and 25 informative
groups in each witness. Equal group weighting covers variable
page inventories. Use E1938's 2,000-draw 95% group ranges with
seeds 1979000 and 1979100 and all single-group deletions.

For a conditional rank, draw 1,999 uniform permutations for
each witness, seeds 1979190 and 1979290. Iterate strata in
(group, page, K) lexical order, interior then final, and preserve
lexical locus order within each stratum. Skip singleton and zero-expectation strata.
The producer uses Python Random.shuffle and the auditor explicitly
swaps with independent calls of the same frozen `randrange` sequence.
Compare the exact equal-group contrasts to the observed with all
ties included. Scaling reciprocal E terms by their common
integer denominator makes exact comparisons possible with no
probability rounding. Preserve the SHA256 of the integer sequence and the centered
range of observed and randomized scores.
Two-sided rank is min(1, 2*min(1+n_lower,1+n_upper)/2000).

LOWER_DISPERSION or HIGHER_DISPERSION requires point and every
deletion beyond the corresponding .10 margin, same-signed 95%
group range, and two-sided conditional rank <= .05 in both
witnesses. Opposite or incomplete evidence is OPEN; insufficient
support is UNASSESSABLE. A qualified group result concerns the
actual matched TRAIN sample. Conditioning can preserve selection
effects and cannot separate ink layout from copied or written
text. No recovering of signs, meaning or language follows.

Verify exact small enumeration, two opposing invented effects,
retention of inert strata, and both completed invented archives
before native use. Target tens of seconds per phase, hard 300s,
512 MiB peak, 4 MiB result, 1 MiB progress. Checkpoint at each group
and every 100 conditional draws. Preserve original partials and
retire remaining passes on failure. No native retry or backfill.
