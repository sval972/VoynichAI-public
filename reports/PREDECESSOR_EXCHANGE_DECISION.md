# The previous word helps assign inflections, but its last two characters often suffice

**Park the whole-word rule.** When the grader chose actual same-lemma noun forms with distinct cases and the same number, knowing the previous word assigned them above chance in both languages. Its pooled gain over the previous word's final two characters was only 1.28 points in Latin and 0.16 in Gothic. Even that ordering reversed in one direction in each corpus. On the broader spelling choices the ending cue won in both languages. Gothic also missed 60% and the five-point echo margin. No transfer.

## What was compared

[Freeze and algebra](../experiments/PREDECESSOR_EXCHANGE_PRACTICE.md), eef3bdd68c. We gave a reader two preceding words, then two alternatives in randomized order. The reader saw no labels or positions. Each candidate appeared once in either assignment, so context-independent word preferences cancel. Training excluded every adjacent pair involving either offered form in **either** role. No filtered tokens were bridged. Indexed counts agreed with separate retained-event counts, the shuffled control matched independent rank selection, and reversing the alternatives or the slots reversed each vote.

[Previously exposed and licensed TRAIN sources](../experiments/SPELLING_TRAIN_PRACTICE.md), Universal Dependencies r2.15, Index Thomisticus and Gothic PROIEL, CC BY-NC-SA 3.0. One pass on each pinned original gave 259,532 and 28,224 adjacent events after exclusions. These are the same editions used in E2285. We ask a related question under different opportunities and exact-form exclusions. Unlike E2285, other variants of the same stem can remain.

## Accuracy by spelling pair

Both directions grade alternating 100-sentence blocks using only the opposite half. Each distinct unordered spelling pair has equal weight, occurrences within it equally weighted. Ties count half. Raw wins/losses/ties below describe occurrences. Decided omits ties and pairs having only ties. All accuracy columns are percentages. Last one and last two use the indicated predecessor cue for a two-character successor ending. One→one uses final characters on both sides. Equal preference always gives 50%.

| Sample | Pairs / exchanges | Whole W/L/T | Whole | Decided | Last two | Last one | One→one | Echo | Shuffle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Latin noun |127 / 804|606/156/42|77.90|78.82|76.62|68.48|65.82|51.92|52.98|
| Gothic noun |125 / 585|318/143/124|64.00|67.18|63.84|55.05|55.11|54.51|50.71|
| Latin surface |128 / 730|468/205/57|65.34|67.46|68.72|57.91|57.96|52.06|47.16|
| Gothic surface |128 / 537|215/136/186|57.66|63.12|60.14|54.86|59.54|52.79|52.23|

Each direction retained 64 hash-sampled eligible pairs and up to eight exchanges per pair. Population totals beyond the stopping point are unknown. The same spelling pair appeared in both directions once in Latin nouns and three times in Gothic nouns. No such repeats occurred across surface directions. Other forms and slots recur. Distinct queries below ignore option order and repeated identical predecessor pairs.

| Graded half | Exchanges / distinct queries | Reused target slots / distinct slots | Whole / last two | Echo / shuffle |
|---|---:|---:|---:|---:|
| Latin noun even |407/356|172/529|83.62 / 78.95|52.75 / 55.47|
| Latin noun odd |397/347|153/525|72.53 / 74.27|51.02 / 50.50|
| Gothic noun even |288/249|148/330|63.40 / 64.19|54.59 / 49.77|
| Gothic noun odd |297/261|126/354|64.79 / 62.95|54.56 / 52.77|
| Latin surface even |385/344|129/477|67.94 / 71.94|55.01 / 41.04|
| Latin surface odd |345/295|123/429|62.73 / 65.51|49.11 / 53.28|
| Gothic surface even |272/230|113/338|59.39 / 58.18|52.34 / 53.08|
| Gothic surface odd |265/234|102/326|55.93 / 62.10|53.24 / 51.37|

## Where the cues separate

Counts within each restriction refer to sampled exchanges. Each percentage reweights the remaining pairs. With matching predecessor endings, last two always ties. The number of such examples is very small.

| Sample | Equal endings, count and whole % | Decisions differ, count and whole / last two % | Both predecessors seen, count and whole % | One seen | Neither seen |
|---|---:|---:|---:|---:|---:|
| Latin noun |13 · 41.67|201 · 52.54 / 48.38|723 · 78.37|77 · 65.44|4 · 50|
| Gothic noun |10 · 66.67|245 · 53.29 / 51.40|414 · 66.69|155 · 62.23|16 · 50|
| Latin surface |11 · 50|209 · 51.18 / 57.46|663 · 66.56|67 · 55.21|0|
| Gothic surface |6 · 58.33|223 · 49.49 / 54.77|347 · 58.53|165 · 57.61|25 · 50|

In that row order, both candidates appeared somewhere in training before exclusion in 637, 420, 444 and 285 exchanges. No candidate remained. Other words with the same prefix and up to three extra letters occurred in 679, 392, 681 and 494. This is a spelling proxy, not a proven stem. Among nouns another eligible successor with that lemma remained in 734 and 510. Only **28/730** Latin and **21/537** Gothic surface exchanges met the full noun annotation rule after grading. Shared usable noun lemma alone occurred in 64 and 46.

The candidates differed in length in 626, 516, 490 and 412 exchanges. Final/nonfinal status matched in 647, 448, 556 and 433, exact original token ordinal in only 41, 30, 32 and 33. Position was withheld but its association with lexical cues could persist, as could topic, repeated contexts and phonological effects. These are dependent choices. The reader does not identify grammar or discover pairs from scratch.

Full aggregate tables retain fractions, support strata, candidate sampling, shared forms and every comparator. Both original totals and eligibility projections matched. Independent arithmetic verified wins, losses, ties and both threshold decisions. 21.47 CPU seconds. No hypothesis about the manuscript follows.
