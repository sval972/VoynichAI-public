# E1866 - Matched piece marginals for shorter forward joining

## Question and scope

E1863 found that free familiar-piece joining gains spelling score
but produces endings too long and misses the joint rule. E1864
found that exact same-line donors do not account for the stronger
global fit. E1865 finds a compensating direction in recorded
widths, but its held line-compensation forecast misses. Test an
explicit within-word constraint instead of assuming a physical
line budget. One piece may come from a stock of very short words.
The control has the same expected number and distribution of
short-stock draws, but samples the two sources independently.
A preference would distinguish joint component selection from
shortening each component's individual distribution.

Park the existing line-span forecast as a width law and park a
native boundary inverse while truth is unavailable. The short-stock
cutoff of one or two EVA signs is fixed here. It defines a narrow
mechanism and does not assign a grammatical or semantic role.

Exact E008 history check misses bounded coverage. Reconciled with
E008, E1859 and E1863-E1865. Two exact E008 derived TRAIN passes.
No protected, raw, images, historical, outside or prior payload.

## Complete laws

Supply the same line-final role as before, but neither word width
nor total line width. E1863 BASE learns role width separately from
shared spelling. Let P be empirical counts of complete noninitial
fitting words and Q be the same counts restricted to width one
or two. Both are normalized independently. The two-piece branch
uses one of four models:

- FREE uses P twice.
- ONE uses P and Q exactly once each, with equal odds for their order.
- IID uses the mixture of P and Q with equal weights for each draw,
  independently for the two draws.
- COND uses ONE's spelling conditional on width, with E1863's
  separate role width. At unsupported widths it uses BASE.

Every two-piece score sums over all cuts of the full word. ONE and
IID have identical individual component marginals and exact mean
concatenated width. They can differ in dispersion and spelling.
Fit a common mixture rate for ONE and IID on E1859's grid by the
average of their two complete final scores within the nested group
criterion. Fit FREE and COND individually with the same grid and
folds. No novelty or held group enters fitting. A missing fitting
stock is unassessable. Report every fit.

## Decision

Compare complete novel-final scores, and all-final complete,
width-only and spelling-only scores. Require 25 groups and 200
novel finals per witness. Fixed equal-group resampling, 2,000
draws and all single-group deletions. Seeds 1866000 plus 100
times witness index plus panel/contrast offsets in code.
Report which of ONE or IID, if either, beats the other and both
FREE and BASE by .025 bits per novel final in the full point
and every deletion, with lower endpoints above zero in both
witnesses. A full win also requires noninferiority to COND in
complete novel-final and all-final width-only scores, using
the -.05-bit threshold for point, all deletions and lower endpoint.
Joint generation requires mean final width, rates at most three
and at least eight, and novelty to pass. Use 19 cohorts and
the observed extreme-range rule plus tolerances .25 signs,
.03 probability for each tail, and .05 for novelty. Only the
joint score and generation result selects a forward model.
Also report whether either improves on FREE with the other
criteria unresolved, and preserve all negative results.

Verify exact small-stock normalization, identical slot marginals
and mean width, different width distribution, sampler and score
factorization, distinct controls and both full-size invented
phases. Budget 300 seconds, 512 MiB and 16 MiB output per
local phase. Expected under 90 seconds per phase. Checkpoint
each fold and simulated cohort. Preserve failed runs and close
unused passes. No native retry. No boundary or language claim.
