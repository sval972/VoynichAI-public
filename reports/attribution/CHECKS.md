# Design checks and reusable guard

[Exact checks, limitations and synthetic plan](LIMITS.md) · [Decision](../E2448_ATTRIBUTION_SUPPORT_DECISION.md) · [Book generator](../../tools/profile_books.py) · All errors and exact moments.

**A model can separate additive terms yet be systematically wrong for the intended question.** Under the frozen invention at 548328b021, the rank-aware estimate on the original pattern has expected error zero with common hand differences alone. Pooling then has expected error −163/24 points. When effects vary across sections, the original witness compares only herbal profiles and misses the equally standardized difference by +8 points in expectation. The stipulated grouping offsets add another 12. There are zero same-sheet pairs of the two focal hands, so that estimator refuses all 768 original books. Wider artificial crossing permits a within-sheet estimate averaging over all five sections. It cancels each common unit shock and has zero expected bias in this construction. Merely extending the design and continuing to use the first available additive witness can still miss by −4 points when section effects vary. Bias cancellation in a mixed case gives no assurance either mechanism is absent.

All 64 estimates available per row and method unless refused (0/64). Entries are bias in points / population SD / count within four points. Vary=1 adds section variation. The target is common plus the mean of the section shifts, hence exactly the common column. Within-four frequency is an error summary, not confidence-interval coverage.

|Pattern|Common|Vary|Offset|Pooled|Rank-aware|Paired|
|---|---:|---:|---|---|---|---|
|original|0|0|none|-6.41 / 1.68 / 3|-0.04 / 4.36 / 37|refused|
|original|0|0|sheet|6.13 / 2.42 / 13|12.61 / 4.79 / 2|refused|
|original|0|0|gathering|4.86 / 3.12 / 26|10.57 / 4.56 / 6|refused|
|original|0|1|none|-6.57 / 2.05 / 7|7.92 / 4.81 / 15|refused|
|original|0|1|sheet|6.31 / 2.39 / 10|20.50 / 5.29 / 0|refused|
|original|0|1|gathering|6.30 / 3.87 / 17|20.55 / 5.88 / 0|refused|
|original|8|0|none|-6.41 / 1.75 / 4|0.04 / 4.75 / 27|refused|
|original|8|0|sheet|5.32 / 2.51 / 24|13.45 / 5.46 / 2|refused|
|original|8|0|gathering|5.10 / 3.35 / 27|12.80 / 5.99 / 5|refused|
|original|8|1|none|-6.51 / 2.08 / 6|8.54 / 4.48 / 14|refused|
|original|8|1|sheet|5.60 / 2.39 / 19|19.97 / 5.68 / 0|refused|
|original|8|1|gathering|5.88 / 3.47 / 20|18.94 / 5.26 / 0|refused|
|wide|0|0|none|-3.13 / 1.18 / 47|0.46 / 3.51 / 44|0.25 / 1.83 / 64|
|wide|0|0|sheet|2.15 / 1.27 / 58|3.52 / 2.99 / 34|-0.64 / 1.67 / 63|
|wide|0|0|gathering|2.45 / 2.04 / 50|4.76 / 3.99 / 31|0.00 / 1.67 / 63|
|wide|0|1|none|-2.88 / 1.42 / 49|-4.43 / 3.02 / 27|-0.14 / 1.63 / 62|
|wide|0|1|sheet|2.57 / 1.73 / 50|0.22 / 3.72 / 44|0.24 / 1.97 / 64|
|wide|0|1|gathering|2.68 / 2.27 / 43|0.52 / 4.25 / 45|0.42 / 1.82 / 62|
|wide|8|0|none|-2.85 / 1.48 / 49|-0.29 / 3.15 / 50|0.59 / 1.86 / 63|
|wide|8|0|sheet|2.50 / 1.38 / 54|4.12 / 3.80 / 29|-0.07 / 1.59 / 64|
|wide|8|0|gathering|2.41 / 2.10 / 50|4.72 / 3.92 / 29|-0.07 / 1.92 / 64|
|wide|8|1|none|-2.99 / 1.42 / 46|-4.40 / 3.13 / 29|-0.05 / 1.78 / 64|
|wide|8|1|sheet|2.45 / 1.36 / 56|-0.15 / 3.79 / 41|0.03 / 1.78 / 62|
|wide|8|1|gathering|2.97 / 1.77 / 44|0.84 / 4.41 / 39|-0.26 / 1.56 / 64|

For linear weights w on observations with deterministic means m, the exact expected error is w·m minus target. Variance is 16Σw² plus, for active unit offsets, 9 times the sum of squared **unit totals** of weights. Complete sign enumeration on a three-entry two-sheet fixture agreed for all three offsets. The wider exact match has ten independent paired differences, variance 32/10. Its performance says nothing about which offsets or interactions occur historically.

**Reusable guard.** [inspect_design](../../tools/profile_guard.py) takes a list of sanitized dictionaries with opaque unit, sheet, gathering, split (train or validation) and profile drawn from the declared 40-cell domain. Each unit has one assignment. Key e.g. H12 uses the registered order. Request split train, validation or both. Each initial and physical deletion result lists the sorted profile order, missing arms, and exact weights or a null vector in [column order](../../tools/profile_design.py). Shared split sheets are flagged globally. Labels alone cannot certify independent observations, authorization or identity. Check physical overlap before splitting, direct matches before assuming common offsets, disappearance and alias after omission before interpreting a control. No file reader or production join.

Run `python -I -B -S tools/profile_limits.py`, `python -I -B -S tools/profile_books.py` (no evaluation argument), `python -I -B -S tools/check_profile_books.py` and `python -I -B -S tools/profile_guard.py`. Tests cover permutations, duplicates, renamed units and levels, alias versus absence, conflicting nesting, split leakage, missing fields and extraneous input. No new study or real response.
