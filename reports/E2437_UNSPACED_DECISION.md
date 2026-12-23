_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2437 | Do combinations of three letters recover row order?

22 December 2026 · Exploratory development · **Stop this test.** ZL favored the recorded order but missed the disruption requirement. IT was below half. Both favored it on the shared roster. This contrast between coverage and transcription uncertainty matters when interpreting the difference between editions.

[Prior work and plan](ordered/PLAN.md) · [Votes, omissions, component comparisons and Wilson ranges](ordered/C.md) · Exact support and attaining assignments · [Read-only restart](ordered/README.md)

## What was measured

Use successive ordinary rows inside one recorded passage. Require 24 letters per row before removing four letters from each end of the unspaced text. Take all overlapping four-row windows. The sample is independent of the word-slot rule used to select E2436, although both draw on many of the same rows. Original quality and segmentation decisions still affect coverage.

At each center letter, count how often its left and right neighbors occur together. Subtract the product of their separate counts divided by the center count, using only the same overlapping triples. Divide by the total number of triples. These residuals sum to zero over either neighbor. They subtract a conditional-independence expectation without generating a random legal text. With row profiles a,b,c,d, take the sign of (a−d) dotted with (b−c). A positive sign gives the recorded order one vote, a negative sign zero, a tie half. Average votes within physical sheets and sheets equally. No dictionary, word index or mark count enters this score.

|Edition|Windows / sheets / gatherings|Win / tie / loss|Credit|Worst sheet / gathering deletion|Inclusive disruption|
|---|---:|---:|---:|---:|---:|
|IT|750 / 40 / 13|369 / 7 / 374|47.06%|45.71% / 44.35%|164/200|
|ZL|254 / 30 / 12|131 / 4 / 119|56.21%|54.70% / 51.88%|24/200|

Only ZL cleared 54% and stayed above half on each omission. Neither reached the top ten. Each disruption permuted all internal rows within each run once, fixing both ends and preserving shared windows. Across 227/119 contributing runs, 977/373 internal rows could change. Each shuffle changed 705–795/221–284 cores. No disruption tied observation. Four of 1,431 IT cores and three of 611 ZL cores had zero residual vector. Exact integer comparisons agreed with independent rational enumeration of neighbor pairings, including all 398 permutations. The resulting ranks benchmark this shuffle, which also disrupts gradual change.

## What changes with the sample

* On 248 common windows from 29 sheets, IT and ZL gave 56.83% and 56.29%. Only nine window votes varied across the 16 possible whole-row choices, reversing in opposite directions in five and four cases. Consistent choices across overlaps allowed **55.73–57.39%**, also attainable at the separate-window extremes in this instance. Forward and backward calculations agreed, including the saved attaining paths. Coverage can matter more than changing readings on a fixed sample. The remaining 502 IT windows gave 44.05%. ZL had only six others. Each subset reweights sheets.
* Requiring all four clipped cores to agree left just 92 windows on 24 sheets. Both scored 53.53%, with 39 wins, two ties and 51 losses before reweighting. The shared subset cannot substitute for the full sample.
* Excluding every opening and closing left 439/159 windows at 47.88%/50.68%. Earliest disjoint windows gave 49.54%/55.02% on 311/134 cases. Strict rows retained all IT windows but only 30 ZL windows at 54.76%. Outside gathering 20 there were 512/182 windows.
* Raw triple fractions gave 56.18%/60.64%, with 398/2/350 and 130/1/123 wins/ties/losses. Raw pairs gave 55.48%/54.89%, with 396/1/353 and 127/1/126. Compared with residuals, triple scores reversed 263/92 signs and pair scores reversed 324/112, excluding ties. The table separates every tie transition. The raw comparisons retain local inventory differences and cannot rescue the result.

## Limits of the artificial exercise

Two invented cores have identical pair counts but different residual profiles. With binary state X the centered credit is (Xa−Xd)(Xb−Xc)/2. For independent fair choices its expectation is zero. With a stationary switch rate of .25, summing the eight switch patterns gives .5625 total credit. The paired artificial tests detected 19 IT and 16 ZL plants in 20 cases, but only **15 jointly**, short of 16. All five joint misses failed size. Independent calls were 0/1/0 IT/ZL/joint. Joint planted recovery has a 95% Wilson range of 53–89%, conditional on this strong generator.

