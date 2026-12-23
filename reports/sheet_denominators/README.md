_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# E2448 · What can actually disagree?

23 December 2026. Internal clarification of published catalogue coverage. **Keep the earlier decision.** For clarity say *all 42 sheets with repeated admitted panels have a single hand label each, and one additional sheet has only one admitted panel*. This describes the admitted entries under the adopted catalogue grouping. No individual writer, independently verified physical joins or production sequence follows.

|Unit and coverage|Supported statement|Main limitation|
|---|---|---|
|[Panels and sheets](BASE.md) · 138 of 169 panels, 43 of 48 sheets|137 panels on 42 repeated sheets. Two vary by illustration only.|Inherited categories and exclusions. The singleton cannot agree with itself.|
|[Within-sheet pairs](PAIRS.md) · 178|64 cross the split. At most 68 pairs can avoid reusing panels.|Neither 178 nor 68 counts independent assignments.|
|[Local support](INDEX.md) · 48/178|Only 13/42 repeated sheets lie in a gathering with another H. Matching I leaves 47 pairs, matching L leaves none.|Even unlike H between sheets always accompanies a change in L within gathering. A conditional rate with no opportunity is undefined.|
|[Groups](GROUPS.md) · 67 of 74|24 sheets retain two groups. 73–100 panel pairs cross groups, including two or three of four unlike pairs.|A combined group can span both numbered leaves. Multiple panels need not add groups.|
|[First failures](EXCLUSIONS.md) · 138 known H values, 23 hidden, 8 absent|H1 accounts for at least 90/169. On the shared sheets equal-weight split differences vanish.|Changing to group averages after exclusions can remove the majority. Shared gatherings need not compare the same sheets.|
|[Catalogue comparison](CATALOGUES.md) · 22/27 earlier, 41/43 later single-profile|A common frame permits 19–22 old positives among the 24 later two-group sheets without changing labels.|Older clarity across both eligible leaves and later uniformity among retained panels are distinct requirements.|
|[Lost detail](CATALOGUES.md#ii--what-could-be-known-without-the-sheet-category-breakdown) · 42 repeated sheets|Without their category breakdown, up to 11 could be mixed for H, or six preserving split margins.|These are information limits, not proposed assignments or rates.|

H is proposed hand, L variety, I illustration. **One missing cross-tabulation** would settle the distinct-group pair denominator. Within anonymous sheet-size and split bands, count frequencies of the two contributing group sizes (allowing zero for no second group), distinguishing which group contains each profile on mixed carriers. Products of the group sizes give the exact denominator and cross-products of unlike categories its numerator. This would still say nothing about independent observers. No request or collection proposed.

## Local checks


```
python -I -B -S tools/check_profile_coverage.py published
python -I -B -S tools/check_profile_pairs.py published
python -I -B -S tools/check_profile_weights.py published
python -I -B -S tools/check_profile_groups.py
python -I -B -S tools/check_profile_exclusions.py published
python -I -B -S tools/profile_catalogue.py
python -I -B -S tools/check_profile_coarsening.py published
```

Detailed reports link the numerical methods and omitted-unit ranges. All four audits complete. No pending run or review.
