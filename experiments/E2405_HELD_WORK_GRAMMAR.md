_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2405 | Can a learned word grammar identify a generator on another work?

Registered 5 December 2026. This is an external known-answer calibration. No Voynich reading is an input. The unit of transfer is a source work, or a generated book for self-citation.

## What earlier results leave open

E1495–97 found that a literal word grammar's advantage on running text could disappear on unfamiliar spellings. E1948 found that a within-word fit could miss repeated words in running writing. E2359 distinguished some generators but confused ordinary and abbreviated script. Its 120 books had only 20 replicate seeds, shared across six families. The 80 books with source prose each used all four works. E013’s historical sham shared the direction of the real abbreviation statistic. This study asks whether a learned ordering of word parts contributes transferable information beyond a character model and adjacent-word resemblance. Inventory

## Four rotations of fixed sources

Use the existing checked editions of Pliny XVI, Virgil’s Aeneid, Dante’s Commedia and Manzoni’s Promessi sposi in that order. Cyclic consecutive works supply fitting, an independent reference measurement, an adequacy calibration and a held query. All realizations of a work travel together within a fold. Exactly four independent underlying works occur across all rotations. Words, traditional endings and types may recur across works. The unfamiliar-type calculation addresses exact spelling overlap. Old analyses used the source traditions. No fresh historical text is claimed.

Use the original E2359 Naibbe v2 78-card adapter and pinned table. Use the same fixed script for plain, er/ur contraction, and its same-site and output-width-matched deletion at an eligible position. This last control can delete a different letter of the same word. These three share their source passage. The er/ur transfer to Italian and Latin is a reconstruction. The historical Fontenay/BnF sham belongs to the separate preparation. Use published E2359 reference Timm books 0–3 in order, checked against their archived digests. They share one implementation and initialization and already appeared in a previous control. Their held unit is a different random realization. No independent self-citation lineage is available.

For a source work start at its integer midpoint, group the normalized source into eight-word lines, generate forward with a separate deterministic seed per work and renderer, and retain the first 2,048 output words. Use 512 for the alternative alphabet-rank alignment and the next 1,536 for each stage. Truncate the terminal line to size. Timm keeps the existing generated row breaks. E2359 excludes its initialization line. Inside-row edges alone enter the repeat measurement. Generated lineation can affect the latter comparison. Naibbe can turn the same input into a different number of output words. No source types are removed to improve separation.

## Reader and decision

Each fit and each held book supplies complete nonempty words. Both laws use the same fitting tokens and the same 25% complete-word escape, half empirical and half an independently sampled geometric-length word with smoothed sign frequencies. The remaining 75% is either a prefix/core/suffix stock or a smoothed terminating character bigram. Initialize the three stocks by thirds, permit empty flanks, retain a nonempty core, use three soft updates and sum over all licensed parses. Every finite word on the frozen 65,536-handle alphabet has probability under both laws. Printed code points are the observed units. This is a generic word grammar. Multicharacter transcription conventions can affect what it learns.

Record mean negative log probability in bits per word and character-model loss minus slot-model loss for all tokens and for the first occurrence of each spelling unseen in fit. Record exact repeats and nonidentical one-edit neighbors, with the actual number of within-row edges. For each law predict the two rates by 32,768 fixed-seed independent pairs. Report observed and predicted fractions and their raw counts. Repeating a word across a row break contributes no edge. Undefined measures lead to abstention.

The primary distance is the mean of six scaled absolute differences. Four compare query with the same law’s independent reference work on all-token gain, unfamiliar gain, repeat frequency and one-edit frequency. Two compare query edge frequencies directly with independent slot draws. Scales in that order are 0.25 bits, 0.25 bits, .005, .02, .005 and .02. Set each offered family's maximum distance to that obtained for its calibration work plus .25. For a call require full support, the closest offered family within its limit and a lead greater than .25. Ties and missing support abstain. The character comparator replaces gains with the two character losses and uses character-law draws. The edge comparator uses just the two reference-to-query edge frequencies. Both receive the same fitting, calibration and refusal budget.

One query per fold and family. Compare all five families, the same bank with the correct family absent, and removal of each of four wrong families. Report separately for each family and each method all correct, wrong and abstaining calls. Four full offers and four true-absent offers per family constitute the decisions. Sixteen other-removed offers per family diagnose particular confusions. They reuse the original four queries. Also list the called wrong family for each mistake.


## Execution

