# E2029 — Voynich replacement-only pairs exceed the pure-addition ceiling

## In plain language

We compared words on different lines and in different
line roles. In the pairs of interest, the longer spelling
can be made by replacing one unit of the shorter spelling
with two, keeping the surrounding spelling fixed. Simply
adding a unit anywhere cannot make the same pair.

Those pairs occur more often than the pure-addition rule
can produce at the same individual word probabilities.
The effect survives both transcriptions and both ways of
counting recorded units. An explicit model that pairs
occurrences without sharing partners can match each full
sample's total. A single mixing weight within each panel
does not keep that fit when we remove one physical group
at a time. The next comparison can test whether related
spellings cluster in groups of three in a way that even
arbitrary isolated pairs cannot produce.

## Exact observed and possible rates

The original 30,633/220,169 different-role opportunities,
99/150 parts and 3,725/11,085 familiar slots reconcile
in 30/42 physical groups. The geometry-only placement
gives 716/2,086 isolated links, equal to the optimistic
link-count limit in these records. Differences between the
constructed rate and the bound arise from the spellings and
allocation cost, given those slot count limits. The
frozen replacement-only coverage gate passes everywhere.

| Transcription | Observed events / groups with events | Observed | Pure-addition ceiling | Constructed isolated law | Optimistic isolated ceiling |
|---|---:|---:|---:|---:|---:|
| ZL typed | 699 / 26 | 30.47 | 15.71 | 86.58 | 102.96 |
| ZL canonical | 1,043 / 26 | 40.78 | 23.87 | 100.94 | 116.03 |
| IT typed | 4,712 / 40 | 31.41 | 15.89 | 55.64 | 64.50 |
| IT canonical | 6,694 / 41 | 46.60 | 24.01 | 66.24 | 74.27 |

All rates are counts per thousand original eligible
pairs, weighted equally by physical group. Observed
event counts are pooled. The pure-addition ceiling
equals IID. A growth-only pair has no common surrounding
template under zero/one allowed units at one shared site.
With independent activity and template it can have no
positive shared-state covariance at the fixed q. The
statistical comparisons below use fixed-fit group ranges.

| Transcription | Above pure-add ceiling | Above constructed rate | Above optimistic ceiling |
|---|---:|---:|---:|
| ZL typed | 14.75 [4.63, 27.96] | −56.11 [−81.07, −33.03] | −72.49 [−104.40, −45.24] |
| ZL canonical | 16.91 [5.60, 30.55] | −60.15 [−91.36, −33.67] | −75.25 [−111.39, −45.23] |
| IT typed | 15.52 [7.93, 25.43] | −24.23 [−37.27, −12.27] | −33.08 [−48.19, −20.29] |
| IT canonical | 22.59 [12.24, 36.76] | −19.64 [−33.67, −6.28] | −27.67 [−43.61, −12.88] |

Every panel meets the frozen rule for an excess above
the pure-addition ceiling.
Every optimistic isolated rate is above the observation.
It bounds each role-pair event by the smaller of two
neighbor mass covers and relaxes conflicts over which slots
can be joined. The tested deterministic placement uses one
partner per occurrence. Each greedy replacement assignment
has fixed marginals, with remaining probability filled by a
normalized residual product. It provides a concrete rate
above the observation throughout.

| Transcription | Mixing weights that fit the full sample | Intersection across full and all deletions |
|---|---:|---:|
| ZL typed | 0.19408–0.22231 | Empty |
| ZL canonical | 0.20650–0.23246 | Empty |
| IT typed | 0.36528–0.41560 | Empty |
| IT canonical | 0.51132–0.55868 | Empty |

Each full panel is individually constructible for this
one rate. The intersection is empty in all four panels.
The frozen verdict is **ADD_EXCLUDED_UNRESOLVED_ISOLATION**.
A group-specific strength or a different isolated law may
behave differently. No other spelling-event rates were
fit, and the numerical room below an upper bound cannot
establish a valid generative account.

## Verification and limits

Freeze `8e05cd9ba9a3a1dc5e230c64bf97d11c70ee0545`.
Both exact archives agree at
`788833f20ecc4245c019791ad89572565eb41622ce6a356f6fa1ba572a72a791`.
Output-only verification reconstructs the physical counts,
packed products, exact transport weights, rate ceilings,
all group intervals and every removal fit. Producer
256.12 s and auditor 479.89 s. The audit exceeded its
five-minute estimate and stayed within 600 s. Both
finished below 121 MiB. Two exact E008 TRAIN passes
consumed and closed, with no native retry.

A surface relationship between recorded forms admits
several possible histories and need not be a historical
replacement. This is adaptive TRAIN with correlated
witnesses, two recorded unit maps and supplied geometry
and word probabilities. The result is a substantive
conditional exclusion, below the separately confirmed
intermediate-breakthrough standard. No reading or language
identification follows.

[Protocol](../experiments/E2029_REPLACEMENT_ONLY_CAPACITY_PROTOCOL.md) |
Closure
