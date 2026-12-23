_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Unfamiliar words favor the original breaks in both verse and law


**The less familiar word favored the original ending over the fixed-width alternative 65.46% of the time in Folger and 59.12% or 53.52% in the two renderings of one law book.** These weighted choices were between eligible positions of the same width. All three panels favored the originals against both reflows through every single-unit omission. This is a way to distinguish some competing endpoints when both sets are given. It does not reconstruct a missing layout.

The separate **end versus body** gap reached **11.55 points** in the original poems, **9.55** in the facsimile law text and **3.27** in the diplomatic text. All three originals exceeded both of their reflows. All fell short of the smaller published benchmark, **16.47 points** (IT), and of **27.32** (ZL). All had ample support under the specified rule. The exposed controls reproduce direction and sensitivity to layout, but fail to calibrate that magnitude. No conclusion follows about the range of other writing.

## What was held constant

[Earlier reflow](HISTORICAL_ENDING_REFLOW_CONTROL.md) measured alternating suffixes. Here every token has a fixed score and an ordinal within an uninterrupted run. Keep the words, order and score inventory, moving only the breaks. For a word seen f times among N retained tokens outside the entire receiving poem or physical page, unfamiliarity is the probability of zero appearances in 3,000 draws without replacement, C(N−f,3000)/C(N,3000). All fits were adequate. Scores remain fixed during omissions.

O is the original, F the primary greedy constant width, A the alternating short/long sensitivity restarting short. The median includes all bounded originals before requiring four lines in **every** layout. Width counts written units and one space per gap. Keep the final remainder. The previous windows and both margins reproduced to published precision. The first margin compares alternating two-letter endings with the stronger rival. The second subtracts the analogous opening advantage. See [prior rules](../literature/notes/EXTERNAL_REFLOW_AND_VERSE_GEOMETRY_20261202.md) and the new checked aggregate files below.

| Panel | Units retained / before | Runs kept / lost | Words | Fit N | F and A widths | O/F/A windows | O margins pp | F margins pp | A margins pp |
|---|---:|---:|---:|---|---|---|---|---|---|
| Folger | 152/152 eligible | 152/0 | 14,684 | 14,572–14,612 | 41 and 31/51 | 1368/1538/1570 | 40.64 / 40.97 | 2.25 / 2.04 | 1.48 / 2.11 |
| AM 302 facsimile | 139/174 | 204/701 | 13,279 | 12,982–13,245 | 51 and 39/63 | 584/724/750 | −0.34 / −0.76 | −0.09 / −0.07 | 0.18 / 0.21 |
| AM 302 diplomatic | 140/174 | 204/700 | 13,277 | 12,980–13,243 | 53 and 40/66 | 584/751/770 | −0.34 / −0.85 | −0.26 / −0.12 | 0.53 / 1.26 |

The poems show a **large** 40.64-point alternating suffix lead and a positive but much smaller unfamiliarity difference. In the law book no original alternating lead is visible despite the end preferences. These metrics can separate. The AM layers have different page eligibility and spellings. Their contrast cannot isolate an editorial effect, and they are dependent views of a single document.

## Same-line comparison

Require ≥3 words. Compare the end with the mean of all same-width body occurrences excluding the initial. Average scored lines equally within unit and units equally across the intersection of the three layouts. The trimmed analysis removes each run's last line in each layout and forms the intersection again. All six comparisons exceed 30 common units and 150 scored lines in each arm. Counts give total / short / no body match / scored / scored with at least one unequal comparison. The last count is a subset of scored. Rates are percentages, gaps and largest absolute omission movements in percentage points. Columns are rounded independently.

| Panel | Arm | Units | Counts | End | Body | Gap | Max move |
|---|---|---:|---|---:|---:|---:|---:|
| Folger | O | 152 | 1824/0/798/1026/971 | 37.38 | 25.83 | +11.55 | 0.51 |
| Folger | F | 152 | 1994/46/840/1108/1045 | 17.94 | 17.83 | +0.11 | 0.25 |
| Folger | A | 152 | 2026/48/881/1097/1039 | 16.99 | 17.75 | -0.75 | 0.23 |
| Folger trimmed | O | 151 | 1661/0/727/934/883 | 38.04 | 26.47 | +11.57 | 0.62 |
| Folger trimmed | F | 151 | 1829/0/773/1056/996 | 17.49 | 17.57 | -0.09 | 0.26 |
| Folger trimmed | A | 151 | 1861/0/806/1055/998 | 16.83 | 17.83 | -1.00 | 0.23 |
| Facs | O | 139 | 1196/8/287/901/864 | 30.87 | 21.31 | +9.55 | 0.47 |
| Facs | F | 139 | 1336/49/346/941/890 | 23.43 | 22.29 | +1.13 | 0.38 |
| Facs | A | 139 | 1362/39/371/952/901 | 23.79 | 23.10 | +0.68 | 0.32 |
| Facs trimmed | O | 139 | 992/2/234/756/723 | 30.25 | 21.68 | +8.57 | 0.52 |
| Facs trimmed | F | 139 | 1132/0/275/857/811 | 22.08 | 22.10 | -0.03 | 0.39 |
| Facs trimmed | A | 139 | 1158/0/300/858/811 | 22.83 | 23.34 | -0.51 | 0.43 |
| Dipl | O | 140 | 1196/8/251/937/898 | 25.52 | 22.25 | +3.27 | 0.52 |
| Dipl | F | 140 | 1363/50/358/955/904 | 20.28 | 22.73 | -2.46 | 0.70 |
| Dipl | A | 140 | 1382/39/394/949/895 | 20.11 | 21.34 | -1.23 | 0.44 |
| Dipl trimmed | O | 139 | 989/2/201/786/750 | 25.02 | 22.27 | +2.76 | 0.57 |
| Dipl trimmed | F | 139 | 1155/0/283/872/824 | 20.55 | 23.16 | -2.60 | 0.71 |
| Dipl trimmed | A | 139 | 1174/0/318/856/804 | 19.79 | 21.48 | -1.69 | 0.44 |

Individual layout results coincide except for the following rows. One poem and one diplomatic page lose all eligible original lines on trimming. The two remaining original individual counts use **1,672** and **992** total lines respectively, with 738 and 204 unmatched, and 0 and 2 short. Their scored counts, unequal counts and rates equal the common values. The other affected arms have the following full individual results.

| Panel | Arm | Units | Counts | End | Body | Gap | Max move |
|---|---|---:|---|---:|---:|---:|---:|
| Folger trimmed | F | 152 | 1842/0/780/1062/1002 | 17.44 | 17.58 | -0.13 | 0.26 |
| Folger trimmed | A | 152 | 1874/0/812/1062/1005 | 16.78 | 17.72 | -0.94 | 0.23 |
| Dipl trimmed | F | 140 | 1159/0/285/874/826 | 20.41 | 22.99 | -2.59 | 0.70 |
| Dipl trimmed | A | 140 | 1178/0/320/858/806 | 19.65 | 21.32 | -1.67 | 0.44 |

Differences of gaps in points on common units, with fixed-fit omission ranges and maximum movements follow. Omissions are leverage checks, without refitting or confidence interpretation.

| Panel | O−F | Omit | Max move | O−A | Omit | Max move |
|---|---:|---|---:|---:|---|---:|
| Folger | +11.44 | 11.03 to 11.78 | 0.41 | +12.31 | 11.90 to 12.78 | 0.48 |
| Folger trimmed | +11.65 | 11.30 to 12.10 | 0.45 | +12.57 | 12.12 to 13.18 | 0.61 |
| Facs | +8.42 | 7.94 to 8.94 | 0.52 | +8.87 | 8.50 to 9.36 | 0.49 |
| Facs trimmed | +8.60 | 8.11 to 9.14 | 0.55 | +9.08 | 8.55 to 9.67 | 0.59 |
| Dipl | +5.73 | 5.26 to 6.32 | 0.59 | +4.50 | 3.99 to 5.31 | 0.81 |
| Dipl trimmed | +5.36 | 4.79 to 5.95 | 0.59 | +4.44 | 3.84 to 5.26 | 0.82 |

**Why a second test matters.** An invented run has rows of word lengths (5), (3), (1,1,1,1), (5). At width five the second line absorbs the first short word. The same fourth short word remains the only scored end. Give the last three short words scores 0,1,1. The original body mean is ½ and the new mean 1, so the gap changes from ½ to zero without any change of scored end. Both layouts also keep the run's final token. Merely observing a difference of gaps cannot establish that newly competing end words differ.

## Opposing ends, including positions without body matches

Within each run discard its final token and every token initial in either layout. Find ends exclusive to O and to its rival by ordinal, even for repeated spellings. Compare every opposing pair in each run and width. Award O one for higher unfamiliarity and half for a tie. Average pairs within stratum, strata equally within unit, then units equally. The difference uses the same weighting for O minus rival absence. Raw wins/ties/losses explain the pool but do not give the weighted percentage.

| Rival | Units | Strata | Pairs | W/T/L | Disjoint / min on omission | O % | Omit % | Difference pp | Omit pp |
|---|---:|---:|---:|---|---|---:|---|---:|---|
| Folger F | 143 | 382 | 1389 | 929/76/384 | 512/505 | 65.46 | 65.22 to 65.92 | +10.56 | 9.93 to 11.06 |
| Folger A | 151 | 459 | 1885 | 1240/108/537 | 659/651 | 67.01 | 66.79 to 67.45 | +12.24 | 11.84 to 12.71 |
| Facs F | 111 | 269 | 767 | 432/60/275 | 344/334 | 59.12 | 58.75 to 59.66 | +8.35 | 7.52 to 9.13 |
| Facs A | 133 | 343 | 998 | 586/77/335 | 442/430 | 64.46 | 64.19 to 64.95 | +12.96 | 12.30 to 13.61 |
| Dipl F | 110 | 283 | 788 | 400/66/322 | 353/342 | 53.52 | 53.10 to 54.01 | +2.49 | 1.60 to 3.22 |
| Dipl A | 131 | 336 | 941 | 449/68/424 | 431/421 | 53.71 | 53.36 to 54.13 | +5.98 | 5.26 to 6.44 |

Each stratum is a complete bipartite comparison. The smaller side gives its maximum number of disjoint pairs. Each whole contrast exceeds 30 units and 100 disjoint pairs, including through omissions. **Consistent original preference** holds in every panel by the predeclared two-reflow rule. Even the weakest lower omission rate exceeds 53%. These are conditional opportunities and no individual trial independence is assumed.

| Rival | Eligible exclusive O / rival | Participating O / rival | Positions used more than once | Uses beyond first |
|---|---|---|---:|---:|
| Folger F | 1067/1329 | 725/738 | 814 | 1315 |
| Folger A | 1223/1526 | 898/923 | 1085 | 1949 |
| Facs F | 646/906 | 420/448 | 409 | 666 |
| Facs A | 822/1020 | 525/580 | 540 | 891 |
| Dipl F | 688/957 | 440/476 | 430 | 660 |
| Dipl A | 821/1054 | 510/556 | 502 | 816 |

A participating position appears in at least one opposed pair. Widths with no counterpart are lost. Extra uses equal twice the pair count minus both participating counts. Runs do not overlap within a contrast. The same writing underlies both contrasts. Recurrent words, shared training and pages from one volume also limit independence.

## Audit, exposure and decision

The [calculation](../tools/historical_lineation.py) and [independent checks](../tools/check_historical_lineation.py) share the pinned historical parser. The checker verifies greedy maximality, ordinal continuity, quartet pairs by position distance, probabilities by successive avoidance, lines by cumulative lengths, endpoints by cuts before and after each token, and omissions by explicit deletion. Synthetic checks include 729 six-word sequences, all small fitting draws, repeated positions, identical layouts, ties, oversize words, unequal strata (pooled 75% versus weighted 50%), several runs and the changed-body example. All passed. Both implementations could inherit a transcription or parser error.

On 20 December only the following already exposed files were reused after digest checks. No new intake, image, old ledger or grade was used. No new held credit. Only aggregates retained.

* [Folger Digital Texts](FOLGER_SONNET_ALTERNATION_FEASIBILITY.md), Shakespeare’s Sonnets, Mowat and Werstine with Poston and Niles, 31 July 2015, FDT 0.9.0.1, noncommercial use. SHA-256 `4edceb55d15b87236a5e46069a1edf813864def60497b9fbd6afb0a6a47cdb6e`. First twelve verse lines in 152 of 154 numbered poems (exclude 99 and 126, no appendix), 1,824 of 2,155 numbered lines. Lowercase alphabetic forms with internal apostrophes.
* [Menota AM-302-fol](../literature/notes/MENOTA_TRANSFER_SOURCES.md), Landslǫg Magnúss Hákonarsonar and amendments, Anna C. Horn 0.9.7, CC BY-SA 4.0. SHA-256 `db6482895891b85e086451c52dea48dd1f1dad208ecfa37a4229e039fa50d718`. [Entity dependency](../tools/menota_headwords.py) `12e56c0474517d1bd650902fbb145671b743e02f39c30958311784a8ceabbf78`. Each layer yielded 5,011 line starts including 1,085 intraword, 174 page events, no column events, two paragraphs and 2,374 complete bounded lines before pairing. Casefold, NFC and combine marks with their base. Preserve barriers from physical transitions, incomplete, split and uncertain material. Both layers already used for reflow. The [separate transfer](E2362_BAR_TRANSFER_DECISION.md) stays closed.

[E1847](E1847_HISTORICAL_FINAL_NOVELTY_REPORT.md) matched two widths and used the other four folds. Wormianus gave +1.76 and −4.00 points on 259 lines per form. Here one width per rendering and exclusion of the entire receiving unit change the comparison. [E1848](E1848_TAIL_REMOVAL_NOVELTY_REPORT.md) changed spelling tails, [E2017](E2017_HISTORICAL_WRAP_INTERVENTION_REPORT.md) checked flexible layout after expansion, [E2346](E2346_HIDDEN_LINE_BREAKS_REPORT.md) offered one-word displacements, and [E2396](E2396_WRITTEN_LINE_ENDINGS_DECISION.md) lacked robust agreed alternation support. None supplies independent answers for the positions used here. The [Irish wrapper](IRISH_LINE_WRAP.md) had no authentic line breaks for this comparison.

