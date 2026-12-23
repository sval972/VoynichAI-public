# E1765 — Test static vocabulary with two disjoint matches on four lines

## Bounded decision

E1764's static-vocabulary inequality remains unresolved.
It compares the average triple rate with a product of
average pair rates. Test the stronger within-cell moment
directly. Four distinct lines give two disjoint pairs and
four projected triples on exactly the same opportunities.
Under independent draws from a static page distribution,
the chance of two matches is the square of that cell's
pair probability. It cannot exceed the triple rate.
Disjoint copy links can reverse the ordering.

## Exact scope and counts

Use exact E008 TRAIN once per phase. SHA history UNKNOWN
in bounded coverage, manually reconciled with E008,
E1697, E1756–58 and E1764. Reuse E1764's aligned exact
slots, line roles and common off-fold familiar stock.
Keep separate strict and common-stock diagnostics.
No fitted word probabilities. Within each supplied page,
role and i class, count every quadruple of slots on four
different lines. Count the three ways to form two
disjoint pairs and the four ways to project a triple.
A disjoint match requires equality inside both pairs.
The matched words in the two pairs may differ.

Given a static identical distribution P and conditional
independence, the pair-pair rate is (sum P squared)
squared and the triple rate is sum P cubed. The latter
is at least the former by Cauchy's inequality. Averaging
with the same opportunities across pages, role/class
cells and physical groups preserves this inequality.
This compares within-cell moments, so a mixture of
heterogeneous page distributions does not by itself
explain a positive gap. Alignment or eligibility
selection can still limit the scope of the inference.

## Gates and limits

Require 10,000 quadruples, 25 disjoint matches, 25
projected triple matches and 20 physical groups.
Use exact observed counts and rational rates, equal
physical-group weights and 2,000 paired group resamples.
Require a disjoint-minus-triple gap >.0001, positive
lower paired endpoint and positive gap after every
single-group deletion. ALIGNED_COMMON is primary and
must agree exactly across views. The separate view
controls are diagnostic, with no threshold rescue.
The expectation constraint and observed finite sample
are distinct. A positive result would exclude a specified
conditional independence account at this scope.

Qualify exact direct slot enumeration, independent
integer quadruple, disjoint-edge and projected-triple
formulas, and the full invented aligned audit. Expected
under two minutes per phase. Hard 180 s/512 MiB,
16 MiB output and 4 MiB progress. Preserve failures and
retire unused passes. No raw, protected, images, outside
access or native retry.
