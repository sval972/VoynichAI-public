# E2046 — Held localization and expansion with a matched edit comparator

## Inputs and scores

Use one producer and one auditor pass on the original derived E013
paired archive, SHA256
`3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
Consult literal history and reconcile E013, E1989, E2009, E2036,
E2039 and E2045's published dispositions. Keep original codepoints,
all accepted/excluded identities, page events and held folds.
No old result body, original source, protected data, Voynich corpus,
image, network or unrelated archive enters.

Use E2045's written-only fold projections. Supply that the shorter
written form has one exactly documented one-for-two replacement.
All written slots are eligible. Keep the actual site and pair
hidden until held scoring. Reconcile the original 9,231 and 1,507
case scopes and the E2045 raw given-site exact, wrong and abstained
counts. RAW's prior predictive comparison motivates using its fixed
conditional output law unchanged for every site predictor. This
repurposes an exposed historical benchmark.

## Blind site distributions

At a queried width and position, let `T` be the number of distinct
fitting written short types with the queried character. SCARCITY
gives the site weight `1/(T+2)`. If the entire shorter query type
occurs in the fitting vocabulary, remove its contribution from the
local and pooled opportunity counts for every site. Retain its
ordinary written counts in the common output law as in E2045.

For every other written type at the same width and position,
look for a longer written type with literal equal flanks.
REPLACE marks a short type once if the output pair omits its
short character. INSERT marks it once if the output pair contains
that character. This can fit an ordinary single insertion.
These are blind cues for a site's propensity. They do not change
the shared allowed output pairs at that site. Both indicators
can occur for one training short type.

For either cue let `A` count cue-positive types among the
`T` matching-character types. Let `mu` be its pooled prevalence
among every other fitting type at the same width and position.
Multiply the scarcity weight by

```
(A + 2*mu) / ((T + 2) * mu).
```

Use factor one when no pooled positives exist. The weight
also returns to the scarcity baseline for an unseen character
or a local prevalence equal to the pool. This gives matched
opportunity adjustment and common shrinkage. Normalize across
all written positions. Use opposite index directions for
auditing the candidate flags and vote counts.

Combine each site law with the same exact E2045 raw conditional
distribution over allowed output labels at that site, including
a distinct OTHER for a pair containing an unseen character.
The product is a complete normalized distribution on
site and output. A legal literal output comes from at most
one site, by the uniqueness of a replacement-only pair.
Score probability of the exact historical site plus output.
The common output law makes paired log differences equal to
the site comparison. Record literal top-one site and expanded
spelling outcomes separately. Ties or an unknown best output
give abstention. Keep the corresponding known-site RAW result.

## Criteria and execution

The primary comparison requires REPLACE to beat both SCARCITY
and INSERT in all-case log forecast. Require the point and every
page deletion beyond .02 bits, and a 95% fixed-fit group interval
above zero. Negative and equivalent follow the symmetric rule.
Each arm needs 100 cases across 25 pages and 100 changed
probability vectors across 25 pages. Count a response only
when the entire normalized site vector differs. Weight page
groups equally. Use 2,000 whole-page resamples, seed 2046000
for all and 2046010 for absent types, with offsets 0, 1 and 2
for REPLACE/SCARCITY, INSERT/SCARCITY and REPLACE/INSERT.
A robust loss to either comparator yields REPLACEMENT_LOSES.
Keep open and unassessable cases. The absence-of-type cohort
and exact guesses are secondary.

Verify true replacement and pure-insertion controls, empty
and matching prevalence cases, query-type subtraction, exact
normalized output against E2045, ties, unknowns, complete
invented archive paths and real receipt shape. Local CPU.
Seven minutes and 768 MiB per phase. Limit decoded output to
4 MiB and progress to 1 MiB. Checkpoint each fit and page.
Preserve original technical failures and retire unused passes
after native failure. No native retry.
