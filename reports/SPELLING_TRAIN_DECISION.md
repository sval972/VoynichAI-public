# Repeated spelling changes did not pass the two historical tests

**Park both rules.** Given a case change, votes across all applicable headwords recovered fewer than one new spelling in three. Using the most similar endings worked substantially better. Without labels, matching stems helped in Latin but the Gothic contrast was small and did not beat the simpler comparison overall.

17 December 2026. [Freeze, pins and licences](../experiments/SPELLING_TRAIN_PRACTICE.md) at 4245b7e4e1. One new local pass over each previously exposed UD r2.15 TRAIN file, Index Thomisticus (Roberto Busa SJ) and Gothic PROIEL (Wulfila Project, Dag Haug conversion), CC BY-NC-SA 3.0. Both pins, sizes and old E2244/E2250 totals matched. E2264 exclusions left 311,635 and 31,596 occurrences after removing sentence starts, of which 78,797 and 6,378 had usable noun case and number. This was monolingual practice. No parallel subjects, translations, held addresses, other splits or real manuscript readings entered.

## Can other headwords supply a missing form?

One vote per donor lemma from the other four folds for the given change. A tie or no applicable change gets zero credit. The alternative uses only donors sharing the longest ending with the input. A [proof](SPELLING_RECTANGLE_PROOF.md) and independent count reconstruction show that voting over results and taking the most frequent applicable canonical rewrite are identical. Carrying the words through the private-marker code preserved all predictions exactly. The following table applies separately to both unencoded and private-marker arms. Each triple gives correct / wrong / silent. Acc and Gen start from nominative singular. Novel requires a changed form absent on both sides of the training pairs.

| Source and change | Opportunities / novel | Copy all | Vote all | Context all | Vote novel | Context novel |
|---|---:|---:|---:|---:|---:|---:|
| Latin Acc | 722 / 609 |113/609/0|219/503/0|647/60/15|219/390/0|554/43/12|
| Latin Gen | 550 / 513 |35/515/0|147/403/0|490/45/15|147/366/0|463/37/13|
| Gothic Acc | 161 / 99 |61/100/0|61/100/0|122/34/5|0/99/0|76/23/0|
| Gothic Gen | 104 / 100 |4/100/0|33/71/0|54/46/4|33/67/0|54/42/4|

Both languages exceeded 20 novel opportunities. Latin votes got **366/1,122 (32.6%)** against 1,017 (90.6%) for context. Gothic votes got **33/199 (16.6%)** against 130 (65.3%). Copy cannot recover a changed target. Both missed half and lost to context. The general change transferred poorly even given the annotations. The baseline shows that many answers were recoverable when the donor's ending mattered. These are lemma-transition counts, with repeated lemmas possible across transitions.

The fragile non-prefix code left vote and copy predictions unchanged. Context changed on 19, 22, 16 and 15 rows respectively, including 1, 5, 2 and 1 direct correct-to-wrong switches. Context totals became 642/64/16, 484/51/15, 120/32/9 and 57/42/5. Novel context totals became 548/46/15, 458/43/12, 73/21/5 and 57/38/5. No arm changes the decision.

## Can the writing discriminate two equally similar options?

A separate grader supplied the query and two alternatives matched in length, prefix agreement and edit distance. Both alternatives had the same case and number. Only one shared the query's lemma. Readers used a bare vocabulary from the other half with all three forms excluded, without counts or annotations. Raw counts shared stems, marginal multiplies the two ending frequencies among types, specificity divides overlap by union. Ties earn half. Every eligible choice fit the cap. Reversing presentation gave complementary scores. Independent direct scans checked 16, 16, 10 and 12 contrasts per arm.

| Graded 100-sentence block parity, from zero | Queries / choices | Raw wins/losses/ties | Raw % | Marginal % | Specificity % |
|---|---:|---:|---:|---:|---:|
| Latin even |31 / 37|28/3/6|84.68|70.70|84.68|
| Latin odd |41 / 49|43/3/3|91.46|54.47|90.24|
| Gothic even |9 / 10|1/1/8|50.00|72.22|50.00|
| Gothic odd |10 / 12|7/0/5|80.00|60.00|80.00|

Each query gets equal weight, averaging its two directions if repeated. Latin's **60** distinct queries gave **86.67%** against 58.47%, a gain of 28.19 points, with 85.42% specificity score. Gothic's **17** gave **66.18%** against 69.12%, a loss of 2.94 points, with 66.18% specificity score. Despite clearing 60% it missed the minimum 30 queries, five-point gain and consistent direction. Thirteen of 22 Gothic choices tied on raw overlap. The comparison is conditional on a supplied choice and its annotations. It does not locate headword pairs unaided.

With the fragile code no raw decisions changed. Latin marginal scores changed in five even and ten odd choices, specificity in three odd ones. Pooled marginal and specificity scores became 46.39% and 90.42%. No Gothic decisions changed. These sensitivities cannot rescue either comparison.

All aggregate rows include fold sizes, unchanged and changed totals, direction checks, exact fractions and flip counts. CPU seconds for the two scoring steps were 4.39 and 2.14 in Latin, 0.41 and 0.39 in Gothic. No cap hit. These annotations and exposed corpora have genre, tokenization and conversion dependencies. The separate context comparison supplies no reason to infer a manuscript grammar or transfer a label.
