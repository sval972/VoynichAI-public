# E1430 — Side-level q transfer across disjoint spellings remains unresolved

4 November 2026. Cycle 71 block 5. Freeze `354d00f783`.
UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

We split the stripped spellings into two sets and assigned each
line to one of those sets. A word was counted only when its
spelling and its line belonged to the same set. This meant the
two panels shared neither exact stripped spellings nor lines.
We compared sharing a `q)-count state across both panels on a
folio side with choosing separate states. Each panel's forecast
on its own was the same in both models.

Sharing scored worse on average in both transcriptions, but
the ranges were wide and included zero. The result leaves
cross-panel transfer unresolved. It falls short of an
intermediate breakthrough and does not change the earlier
full-panel side gain.

## Evidence

Scores are equal-physical-group bits per scored side, with
paired resampling ranges.

| Witness | Selected / original targets | Informative sides / groups | Shared minus independent |
|---|---:|---:|---:|
| ZL | 1,491 / 2,979 | 52 / 29 | −.018417 [−.250819, .169593] |
| IT | 3,958 / 7,992 | 76 / 40 | −.060093 [−.336640, .168867] |

Both support gates passed. The fixed split removes about half
the targets. One hash partition and one state strength were
tested. The design rules out overlap of exact stripped spellings
and lines between the panels. It still allows shared fragments,
layout differences, and uncertain generalization across panels.
Neither the independent gain rule nor the small-gap rule passed.

## Verification and next step

The two paths verified line identities, disjoint assignment,
identical individual panel forecasts and normalized side
likelihoods. They agreed on all scored sides. Six sealed
derived TRAIN passes are closed. No validation data was accessed.

Park the exact `q` side forecasts and partition. The cycle
review proposes a different unit-level question about whether
gallows identities retain their contextual preferences when
they occur inside three-character groups.
