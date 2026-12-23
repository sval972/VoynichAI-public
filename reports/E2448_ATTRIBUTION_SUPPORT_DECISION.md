# E2448 • Which differences remain identifiable after physical losses?

22 December 2026. Exploratory structural inventory, closed. [Precommitted design and prior evidence](attribution/PLAN.md) at 24b61b302d, registered c882c4f105. No manuscript response was measured.

**No difference between attributed hands survives every loss.** The same is true of Currier A versus B. Three illustration comparisons survive, H versus P, H versus T and P versus T, only as possible adjustments under a common additive model. No writer, language or subject effect has been demonstrated. For a future analysis keep combined strata where the assumed borrowing cannot be defended.

### Why the panel total is misleading

The scope check verified 47 TRAIN and 27 released VAL groups. Of 169 panels, 8 lack assigned hand and 23 further panels lack an admitted stratum. The 138 remaining panels cover 67 groups, 43 sheets and 13 gatherings. Fifteen sheets occur in both splits. The two readings' metadata agreements are eligibility checks. No second classification or replication is assumed. Of 40 theoretical cells, only ten occur. For example 79 panels have profile 1AH, while 3AS and 3BH each occur on just one sheet.

Each occupied cell gets a symbolic mean m. Code H for hand (1235), L for Currier label (AB), I for illustration (BHPST). Thus 1AH is hand 1, A, herbal. A key such as H12 denotes first minus second level named. Missing codes and hand 4 are outside the fixed model. A coefficient difference is identified when some combination of observed means gives it for **every** additive parameter vector. For H12 one witness is m(1AH) − m(2BH) − m(3AS) + m(3BS). Losing q8-2 destroys 3AS. Then adding 1 to hand 1 and subtracting 1 from A changes H12 by 1 with every surviving mean unchanged. Both hands remain. By contrast, losing q8-1 eliminates hand 5.

|Scope|Panels / sheets|Occupied / rank / nullity|Estimable of 17|After every loss|Without q20, panels / sheets / estimable|
|---|---|---|---:|---|---|
|Development|138 / 43|10 / 9 / 2|17|IHP IHT IPT|117 / 37 / 9|
|TRAIN|87 / 34|9 / 8 / 3|14|IHP IHT IPT|76 / 30 / 7|
|[Released VAL](attribution/validation.json)|51 / 24|4 / 4 / 7|0|none|41 / 20 / 0|

TRAIN lacks hand 5. VAL adds 5BH on one sheet. Without q20 the development contrasts left are H23 H25 H35 IBH IBP IBT IHP IHT IPT, with TRAIN also lacking H25 H35. The two unavoidable null dimensions come from reallocating constants across three sets of indicators. The [older E1058](E1058_TRAIN_METADATA_ADDITIVE_ALIAS_REPORT.md) retained a different level set including missingness, giving 16 columns, rank 11, nullity 5 including three additional aliases. This audit cannot update its old sample. Nor does borrowing offsets manufacture the missing rectangular crossing within variety or satisfy E007's replication requirements.

### Exact loss and matching certificates

Columns S and G list **all** fatal single units. The minima are counts for any failure / loss of an arm / alias while both arms remain. A dash means impossible. Every minimum set was checked by two enumerations. Any loss can be reduced to the union of the carriers of every vanished profile without changing which profiles remain. Hence all minimum sets occur among the 1,024 profile subsets, including unintended simultaneous losses. The last column gives disjoint direct pairs using distinct sheets / distinct sheets with different gatherings per pair / entirely disjoint gatherings.

|Key|S|G|Min sheets|Min gatherings|Pairs|
|---|---|---|---|---|---|
|H12|q8-2|q20,q8|1/8/1|1/4/1|0/0/0|
|H13|q17-2,q8-2|q17,q20,q8|1/8/1|1/3/1|0/0/0|
|H15|q8-1,q8-2|q20,q8|1/1/1|1/1/1|0/0/0|
|H23|q17-2|q17|1/8/1|1/3/1|1/1/1|
|H25|q8-1|q8|1/1/4|1/1/4|1/1/1|
|H35|q17-2,q8-1|q17,q8|1/1/1|1/1/1|1/1/1|
|IBH|none|q13|4/5/4|1/1/4|3/3/1|
|IBP|none|q13|3/3/4|1/1/4|0/0/0|
|IBS|q17-2|q13,q17,q20|1/5/1|1/1/1|0/0/0|
|IBT|none|q13|2/2/4|1/1/-|1/0/0|
|IHP|none|none|3/3/23|2/2/9|3/3/2|
|IHS|q17-2|q17,q20|1/7/1|1/2/1|1/1/1|
|IHT|none|none|2/2/4|2/2/4|2/2/2|
|IPS|q17-2|q17,q20|1/3/1|1/2/1|0/0/0|
|IPT|none|none|2/2/4|2/2/4|1/1/1|
|IST|q17-2|q17,q20|1/2/1|1/2/1|0/0/0|
|LAB|q8-2|q20,q8|1/16/1|1/7/1|1/1/1|

Only IHT (1AH with 1AT) and IBT (2BB with 2BT) offer any same-sheet comparison, one each. IHP also has a shared gathering. Direct H23, H25 and H35 occur only at BH. In particular H23 has three versus one sheets, in three versus one gatherings. No within-sheet hand difference exists. The three scope files give every matched context's sheet and gathering counts, overlap lists, feasible packings and matching upper certificates under `direct`. The packing maxima for different contrasts cannot be added.

### What changes when effects can vary?

For each focal level pair, difference its two prediction rows at each fixed setting of the other factors. There are 60 hand, 20 variety and 80 illustration targets. The entries below give rank / identifiable targets, including extrapolations. No missing panel becomes observed.

|Model|Development|TRAIN|Released VAL|
|---|---|---|---|
|Additive|9 / 160|8 / 130|4 / 0|
|Plus hand × variety|9 / 105|8 / 95|4 / 0|
|Plus hand × section|10 / 48|9 / 42|4 / 0|
|Plus variety × section|10 / 70|9 / 50|4 / 0|
|All two-way interactions|10 / 11|9 / 9|4 / 0|
|Free cells|10 / 11|9 / 9|4 / 0|

Only the eleven direct comparisons survive unrestricted cells. Even robust additive adjustments can have thin direct support. For example IPT can borrow an H–T difference across strata if 1AT vanishes, but its only direct match then disappears.

Certificate ledgers use zero-based indices into each state's own sorted order for weights and into [indicator order](../tools/profile_design.py) for failures. A failure's null displacement and zero give identical predictions. Independent augmentation, substitution, matching barriers, minimum-loss and invented checks passed. Receipt SHA256 3bbd5f124bb3352362e4b3306d0eeb8dd821c2c7f5b5665ecf9b66c78644d46e. Verify only with `python -I -B -S tools/profile_run.py audit`. The measurement is spent. No rating, confirmation or follow-up registration. [Independent design checks](attribution/CHECKS.md).
