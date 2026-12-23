_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# How many paired leaves could survive losing one gathering?

21 December 2026 · Planning only · **Seven discordant sheets can suffice and ten guarantee it on this geometry.** Seven have to be distributed one per gathering. The geometry allows a comparison under favorable assumptions. It provides no evidence that enough visible disagreements exist. Keep the trial and readers on hold.

## What was counted

The [previous five-sheet comparison](../PLANT_SWAP_DESIGN.md) exchanged two leaves on the same sheet. Here a leaf supplies its two faces, with at most one decision for its whole sheet. The [counter](../../tools/repeat_flower.py) checked the original pinned 80-side roster (41 leaves, 25 sheets) against the pre-outcome denominators under the 74-group guard. It reused the earlier 28 qualified leaves and checked their two faces, ownership, sheet and minimum word-count support. No new selection, image, word identity, color measurement, trait label, prior score or reader. Full distributions and deterministic ranges.

|Gathering|Leaves per included sheet|Sheets|Leaves|
|---|---|---:|---:|
|1|2|1|2|
|2|1, 1, 1|3|3|
|3|2, 2, 2, 2|4|8|
|4|1, 1, 2|3|4|
|5|1, 2|2|3|
|6|1, 1, 2|3|4|
|7|1, 1, 2|3|4|

A visible discordance needs both faces assessable and opposite binary states on at least one leaf. For K contributing sheets, let M be the largest contributing count in one gathering. The worst deletion leaves K−M. With six or fewer, at most five survive. Seven through nine can leave 3–6, 4–6 or 5–7 respectively. Ten always leave at least six because M≤4. Even all 19 leave only 15. Exact enumeration of all gathering loads agrees with the minimum feasible M, the smallest integer m with Σ min(m, gathering capacity) ≥ K. Existence of a discordant leaf gives an upper bound on useful information. Multiple leaves can conflict or tie.

## Invented opportunity scenarios

Under independent face labels of prevalence p, discordance has probability d=2p(1−p). Let v be the probability **both** faces on a leaf are visible, independent of trait. For m leaves on a sheet the independent chance of contributing is 1−(1−dv)^m. If discordance is perfectly shared and visibility still independent across leaves, the chance is d[1−(1−v)^m]. If even the usable discordance is completely shared, the chance is dv. These cases preserve marginal usable probability per leaf. Different sheets are independent in this arithmetic.

Percentage chance of retaining at least six after **any** gathering loss, under the stated inventions

|p|v|Independent leaves|Shared discordance|Shared usable discordance|
|---:|---:|---:|---:|---:|
|.10|1|5.20|0.92|0.92|
|.10|.7|0.74|0.22|0.10|
|.25|1|69.95|35.55|35.55|
|.25|.7|26.70|13.94|7.60|
|.50|1|95.22|76.00|76.00|
|.50|.7|61.11|42.94|27.59|

Convolve the individual sheet indicators within each gathering. Combine gathering counts j by updating (K,M) to (K+j,max(M,j)), then sum probabilities at K−M. Exact rational results agree with direct enumeration of tiny face and visibility combinations and with explicit single-gathering omissions on unequal clusters. Unlisted mass is zero. Run `python -I -B -S tools/repeat_flower.py test` on inventions. Recheck the 74-group guard before the metadata command `python -I -B -S tools/repeat_flower.py metadata`.

## What would still be missing

These are opportunities under hypothetical prevalence, not statistical power. A drawing convention on rectos could align text amount with drawing area even in a collection with many discordances. Larger pictures are easier to inspect, and clipping could hide the only terminal structure. An absent bloom, an obscured upper end and a visible contrary shape must be distinguished. Readers could agree on damage or disagree about the plant. Gathering style can reduce effective replication further. Neither assigning equal votes to sheets nor matching two faces makes the assignment random.

