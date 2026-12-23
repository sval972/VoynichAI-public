_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# When two ambiguous spellings give one answer

17 December 2026 • **Both invented tests passed.** Each view alone loses a different choice. Together they gave every boundary and enabled prediction of a withheld third spelling on all 400 answers in each of two systems. When both views hid the same choice the reader always withheld the complete answer. The [report-only transfer audit](THIRD_READING_HEADROOM.md) found no established population for comparable incremental credit in existing readings.

[Freeze and proofs](../experiments/QUARTET_CHALLENGE.md) at 3b9ea866a9 • Start • Prediction commitments • All counts. One synthetic attempt, 16.61 CPU seconds, 73,515,008 bytes peak working set. All support and resource checks passed. The earlier [practice pass](PAIRED_CUT_DECISION.md) left open whether either view actually needed the other.

## What is identifiable

Hold the surrounding text fixed and balance the four possibilities obtained by swapping the first two units and independently swapping the next two. In A and B, XY and YX give the same left input with different first cuts. XZ and ZX do the same on the right. Even with the book, true unit count, third mapping and quartet context, an answer based on one view must repeat across two equally frequent incompatible truths. This gives at most 2/4 exact own segmentations or third strings, attained by taking one representative per visible input. No model for letter frequencies is needed. The balance matters. Unequal frequencies would change the best guess.

Jointly the final pair of symbols identifies the last unit, so induction gives a unique parse. B defeats immediate left-to-right identification because Y and W begin alike yet consume different lengths. Both families still have decisive final markers. In redundant R, XY and YX coincide on both sides, differ in their first paired cut and give different third strings. No certain complete answer exists. Some other paired boundaries remain certain.

The observed maximum numbers correct given input and count, summing the largest truth multiplicity per identical input, matched those proofs. Each cell gives complete cuts / third spelling out of 400. Single readers are graded only on their own cuts.

| System | Left | Right | Joint |
|---|---:|---:|---:|
| A and B each |200 / 200|200 / 200|400 / 400|
| R |200 / 200|200 / 100|200 / 200|

## Paired decision

The unchanged learner received 2,000 distinct observable training pairs per family, without isolates or latent information. Duplicate latent proposals rejected were 10, 11 and 5. No quartet needed replacement. All held pairs were absent from fitting, with 400, 400 and 200 distinct inputs. Each family kept all four truths in all 100 quartets. We predicted once per distinct observable pair. Every planted segmentation was legal. The oracle and learned books gave identical results.

| System | Candidates → retained / true | Full paths | Unique exact | Correct / proposed / true interior cuts | False unique / invalid |
|---|---:|---:|---:|---:|---:|
| A |1980 → 15 / 15|400|400|3612 / 3612 / 3612|0 / 368|
| B |1518 → 15 / 15|400|400|3572 / 3572 / 3572|0 / 362|
| R |799 → 15 / 15|400|0|2756 / 2756 / 3588|0 / 200|

Every true piece was learned, with no extras or borderline support. Each positive family cleared 80% exact, 95% precision, 75% recall and the 5% false-call ceiling with at least 100 examples of each kind. All 400 R answers were ambiguous. Even counting lucky unique guesses against the reader, the rate was zero against a 5% ceiling. On R, 76.8% of true cuts were still forced.

Changing the held right spelling at the same length changed 400, 400 and 200 distinct inputs. Respectively 32, 38 and zero were legal and coincided with other held pairs. None coincided with fitting. Every remaining mismatch lacked a path under the correctly trained book.

## Withheld third decision

Only after freezing each paired book did we use third spellings in training. Unique paths of matching length contributed 2,000, 2,000 and 1,601 votes at the training-word level. R lost 399 to ambiguity. No other exclusion or conflict occurred. Each book yielded all 15 correct third associations with unanimous support from at least two distinct words per piece. No held third length was supplied.

A and B each gave **400 correct, zero wrong and zero silent**. Both exceeded 80% exact and beat each single-view ceiling by 50 percentage points against 25 required. R had zero calls, again below 5%. Every positive quartet gave four exact whole segmentations and four exact third answers. Every R quartet gave zero calls on both tasks. The counts file's quartets rows give exact and unique segmentations, exact and called thirds, then correct and proposed cuts. All sums and gates were checked against the saved aggregate. Toy checks included 660 contextual cases, explicit path and fit calculations, conflicting votes and relabeling. The run checked path intersections and separately reconstructed correspondence votes and complete answers. All three prediction commitments preceded grading.

## Controls and limits

* Disrupting training changed 2,000, 2,000 and 1,999 pairs, all changed pairs invalid and none shared with held. The books kept every true piece plus 571, 502 and 176 extras. Every genuine query was ambiguous. Only 188, 174 and 1,706 cuts remained forced, all correct. Isolates alone gave no paths.
* Diagonal alignment gave zero exact answers, 88, 88 and 84 wrong unique calls, the rest no path. It hit 268/1,088, 272/1,012 and 272/964 proposed cuts and called 84/368, 86/362 and 42/200 invalid pairs.
* Each single-view oracle at true count and each separately fitted single-view all-path reader found all 400 inputs ambiguous. True → learned marginal book sizes were A 15→74 left and 15→83 right, B 12→82 and 15→59, R 15→77 and 10→30. Every true marginal string survived. With fewest pieces and ties silent, wrong unique left/right counts were 180/168, 154/172 and 164/72 under true books and 116/118, 210/94 and 84/172 under learned books. None was wholly correct. Shortest viable next piece split every symbol and always erred. Own-side partial cut counts are in the aggregate.

