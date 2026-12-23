# E1935 - Can the same observed word halves account for near repeats?

## Decision

E1932's exact page recombination leaves the aggregate rate
of identical words almost unchanged. It did not measure
whether words differing at one sign behave the same way.
A model in which observed half stocks already account for
related spellings predicts a similar conditional result.
Processes that pair particular related words across lines
can instead leave a local excess despite the fixed stocks,
roles and midpoint signs.

E1381–84 examined length-conditioned concentration,
off-fold novelty or verified short-distance links.
E1782 bounds whole-word equality links with independent
residual draws on a different aligned familiarity panel.
This experiment uses the exact E1932 within-page finite
counts and studies a new outcome at all cross-line pairs,
with no lexical fit, dictionary, donor weights or new
concentration. The earlier outputs remain as they were.

## Scope and exact targets

One producer and one auditor pass on the known strict
E008 EVA TRAIN archive. Literal hash history returns
UNKNOWN in the bounded index, checked manually against
E008, E1384, E1782, E1932 and E1933. Preserve all 682 and
1,575 original lines in 43 and 45 physical groups. No raw
transcription, alternative witness, images, external,
protected results, reopened exact passes or retry.

For each word of width w retain the existing midpoint
cut after floor(w/2), word role, midpoint signs and
literal page. One-sign words stay fixed. Use the exact
HEAD_FIXED and TAIL_FIXED E1932 exchangeability laws.
Doubly mobile support requires >=200 tokens in matched cells
with both pieces varying and at least 25 groups with a
mobile cell spanning multiple lines in each witness.
Report support before computing near-repeat rates.

A near repeat is an unordered pair of equal-width words
with exactly one differing sign. Score all such opportunities
on different lines of one literal page. Counts include
near repeats whose substitution falls at a midpoint sign.
The variable half must differ once when the fixed halves
are equal, or match exactly when the fixed halves differ
once. Same-cell moving halves are drawn without replacement
and different cells independently, respecting duplicate
stock occurrences. Use this exact decomposition to find
expected counts, with no sampled null and no dropped cases.

Denominators are all cross-line equal-width opportunities,
including geometry where the fragments cannot change.
Show all within-line and all-page rates as fixed diagnostics,
and report the all-width opportunity and actual exact-match
counts independently to reconcile E1932 at closure. No
requirement that a learned model know the target inventories.

## Decision and guard

Use equal physical group weighting. For both directions
and both witnesses require observed minus expected >5 per
thousand equal-width pairs at point and all group deletions,
and a positive 95% group resampling interval, for a robust
residual. Joint equivalence needs every point, deletion and
interval within ±5. Negative departures require the mirrored
rule. Otherwise open and report every comparison. The
within-line and all-page panels are descriptive. Use 2,000
paired group draws, seeds 1935000 plus 100 per named witness
(ZL then IT), ten per endpoint and the alternative index.
A positive outcome leaves exchangeability at this exact
level insufficient. It does not select word-edit causation,
individual position history, a language or a decipherment.

Qualify exact finite shuffles, both half directions,
protected and fixed-cell guards inherited from E1932,
independent observed and expectation counts, and both
full-size invented phases. Include a planted near-only
example and a fixed reference case. Expected local CPU
less than one minute per phase, cap 300 seconds and 512 MiB,
4 MiB output. Checkpoint support and each physical group.
Preserve original failures and retire unused passes.
