_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Why can shuffled words still improve a forecast?

21 December 2026. **The apparent improvement was broad.** In all 20 shuffled reading-by-seed cases, every fold made a positive contribution versus base. In each case at least 37 of 45 sheets contributed positively. A single fortunate fold cannot explain the phenomenon. The receipts do not identify its cause.

This is accounting on the forty saved E2413 shuffle and copy receipts. No development fit, historical material, original layout file, newly scored outcome or revision of the [decision](../E2413_REMOTE_WORDS_DECISION.md). [Every draw](accounting.md) · case totals and support · 1,800 sheet contributions · 200 fold contributions, training key counts and full weights.

|Control|Mean gain|Mean over disruption|Positive sheets per draw|All five folds positive|Seeds passing original screen|
|---|---:|---:|---:|---:|---|
|Shuffle IT|.00582|.00247|37–44|10/10|3, 7|
|Shuffle ZL|.01048|.00422|37–43|10/10|0, 2, 3, 7|
|Copy IT|.00555|.00216|37–45|9/10|7|
|Copy ZL|.00858|.00359|33–42|7/10|2, 3, 7|

The two readings share the generator. Each seed has the same underlying bags across arms. Only 3 and 7 pass jointly for shuffle and 7 for copy. Seed 3 IT shuffle, for example, has 44 positive sheets. Its strongest contributes .00109 of .01035 bits per token. Omitting it gives .00947, positive as required but below the original full-sample bar. No new pass condition. Net is the difference versus a separately fitted comparison with reassigned lookup keys.

All event-anchor references had a known key and a nonempty donor. A reassigned pool changed on 95.30–99.48% of references per case. Every one of the 17,427 IT or 6,344 ZL events per case had a changed pool somewhere and a changed component value at the answer. The receipts give support globally and vocabulary size, movable and changed keys by fitted fold. Universal event support implies support on all evaluated sheets. They **do not** save fold-specific reference counts or the identities, sizes and compositions of the actual contributing donor sets. Weight means below give each of the 50 fits per row equal weight.

|Control|Base shape|Added shape|Added exact|Disrupted reassigned|Page weight base → added|
|---|---:|---:|---:|---:|---:|
|Shuffle IT|.160|.117|.155|.142|.311 → .309|
|Shuffle ZL|.204|.139|.226|.202|.177 → .175|
|Copy IT|.135|.098|.141|.129|.228 → .226|
|Copy ZL|.185|.129|.194|.176|.130 → .128|

Adding a component reallocates weights throughout the mixture. Exact weights ranged from .0955 to .4671. A weight is not an incremental score. The [generator](../../tools/remote_cases.py) first drew a topic per side. Shuffling broke the intended page assignments but kept the finite bag in each fold and strict-status class. Copying depleted the same bags, sometimes drawing from recent words on the current line. Neither procedure enforces a common marginal across folds. All 128 possible words have the same edge and length class and distinct words differ at least twice. In the [selector](../../tools/remote_mixture.py) each side counts equally after exclusion. A frequent type selects many sides. A rare one can select a different mixture of long and short sides. Both exact and shape can modify the marginal forecasts. The receipt totals cannot separate that from random co-occurrences, conditioning on a finite bag, residual fold composition or fitting a more flexible mixture.

## A checked example with no target information in the anchor

Four invented spellings x, A, z, B have the same length and edges and differ in two interior characters. Fitting side one contains x A. Side two contains z B B B. Compare two equally likely orders of a fixed held pair A, B at two events each having only anchor x. There is no difference in topic or anchor cue between events. Swapping x and z is legal by shape and document count. Remove the original x for both keys.

In vocabulary order x, A, z, B, the token marginal U is (1,1,1,3)/6. The exact side distribution E is (0,1,0,0), and the reassigned distribution R is (0,0,1,3)/4. Shape S is their equal average. To isolate the arithmetic take a base of half U and half S, then replace a quarter of total mass from S with E or R. These are illustrative fixed mixtures.

|Law|x|A|z|B|
|---|---:|---:|---:|---:|
|Base, units of 1/96|8|32|14|42|
|Added|8|44|11|33|
|Disrupted|8|20|17|51|

In **both** permutations the added-to-base probability product ratio is 44×33/(32×42) = 121/112, and versus reassignment it is 44×33/(20×51) = 121/85. Mean gains are +.05575 and +.25474 bits. A second B in place of A reverses the first comparison. The fitting counts, side normalization and the arbitrary held bag suffice here. Nothing in this example measures how often that happened under E2413.

A future study could require the right anchors to beat a comparator that has exactly the same opportunity to smooth frequencies. For example, keep predictions, weights, evaluation bags and support fixed and test the assignment of anchor information within prespecified comparable settings, after verifying that the proposed swaps preserve the relevant dependencies. Merely adding a new way to average sides does not isolate the information in which word was seen. This is a design caution, with no new test here.

## How fold contributions can be recovered from receipts alone

[Search](../../tools/remote_receipt_folds.py) · accounting and exact enumeration. Run Python with -I -B -S on the latter file. All readings and replicates have the same 45 contributing sheet identifiers. A fold's assessment count is the all-event count minus the corresponding saved inner tuning count, since every other sheet is assessed exactly once in inner fitting. The order and nonempty-anchor condition are fixed within side, independent of the other folds. IT counts are 3651, 3839, 3086, 5757, 1094. ZL counts are 1173, 1490, 999, 2199, 483.

1. [Unchanged method](../../tools/sheet_pair_coverage.py) requires 48 sheet slots, sorted by split composition then the fixed hash, dealt modulo five. For each fold enumerate all subsets satisfying **both** event totals and a size from its slot count minus three up to that count. Packing IT×8192 + ZL is lossless because total ZL is 6344. Modular suffix subset sums prune only impossible continuations. Final tests use exact totals. A small exhaustive combinations oracle checks the pruning. There are 538, 2628, 1535, 235 and 152 subsets respectively.
3. The search visited 98,179 nodes, below the 12 million cap. Exactly **one** assignment of the contributing sheets survived. The 9, 9, 10, 9, 8 assessed sheets per fold reproduce every count in all 40 receipts. No claim about the identities of unused sheets or the true label composition of those contributing. This recovery assumes the recorded algorithm and receipt integrity. The contribution of sheet h is its saved log gain divided by its own count and by 45. Summing over a fold gives its additive contribution. Totals, original screens and all omissions agree.
