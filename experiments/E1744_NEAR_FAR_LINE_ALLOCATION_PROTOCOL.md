# E1744 — Does the same-page spelling cue decay across lines?

## Bounded decision

Select a complete word forecast comparing a short line neighborhood
against distant lines and a page pool. A stable page vocabulary
favors pooling. Local bursts of exact forms favor nearby lines,
even at the same total chance of predicting a donor spelling.
Spacing of recurring formulas could instead favor distant examples.

E1741 and E1743 establish a matched same-page advantage over
companion pages and narrow its interpretation. E188's within-line
pairs and E1283's earlier-word recency address different scales.
E1294 tests variant gain on immediate audited flanks, and E1411
tests direction within lines. This study concerns exact spelling
choice between lines of one page, with both order directions
matched. Park causality, external controls and protected transport
until this more specific within-page contrast is known.

## Inputs and model

Exact E008 TRAIN archive, one producer and one auditor pass.
SHA history unknown within the bounded index. Manual review
reconciles E008 and E1719/E1740–43. The two witness projections
remain separate. Only original source order of retained eligible
loci defines distance. No claim about physical distances or
historical order. Omit the entire target line. For every role,
i class and off-fit familiarity cell, split donors by order side.
NEAR is one or two retained lines away, FAR is three or more.
Per side and cell, match the counts to min(16, available NEAR,
available FAR), selecting by the inherited E1741 location hash.
A zero side contributes zero donors to both. Combine matched
sides. FLAT pools the exact same selected NEAR and FAR examples.

Use the E1740 CAL_CLOCK model fitted outside the scored physical
fold. Each of NEAR, FAR and FLAT takes the same .10 mixture in
each available role/class/familiarity cell. Inactive cells stay
at BASE. All three assign identical mass to the union of both
selected pools. A miss has identical probability under all three.
The comparison requires no union calibration, since the common
probability cancels in all pairwise log scores. Target spelling,
width, i class, familiarity and membership are not forecast
inputs. Other retained lines are supplied to all three.

## Frozen decisions

Comparable sites have any matched cell before learning the
target word. Require at least 500 comparable words in 20
groups and 150 union hits in 15 groups per witness. Equal group
mean paired log score per comparable target, 2,000 resamples.
A win requires >.015 bits over both other models with both
lower endpoints >1e−10 in each witness. FLAT win supports pooling
at these distances and budgets. NEAR or FAR win supports its
particular scale. Neither win with adequate support is unresolved.
Keep HIT, NOVEL and ACTIVE diagnostics separate. No directional,
causal or absolute model adequacy claim. No comparison uses any
outcome from reused validation material.

Qualify equal side budgets, order reversal invariance, known
near answer, exact no-gap control, normalized finite mass and a
full invented audited pipeline. Expected under 60 seconds per
phase, hard 180 s, 512 MiB, 16 MiB output, 4 MiB progress.
Preserve failures and retire remaining passes. No raw transcription,
images, reused validation, FINAL, provider TEST, outside access
or native retry.
