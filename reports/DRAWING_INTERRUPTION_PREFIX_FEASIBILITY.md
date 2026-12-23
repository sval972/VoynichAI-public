_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can the beginning of a written run predict the beginning across a drawing?

**Decision, 1 December 2026.** Close at the prospective power check. Fifteen jointly located interruptions on 13 parchment sheets had suitable ordinary neighbors in both transcriptions. Even with perfect agreement between witnesses, the chance of detecting the specified ten-percentage-point increase was about 32%. The requested chance was about 80%. The drawing-edge spellings remain unscored.

## What the historical examples predict

Claire Elizabeth Thomson describes a word begun twice around a hole in British Library Lansdowne 851, f102v, FR19. The unfinished first attempt and the completed second attempt share their first three letters, þ-o-r. She also reports repetition on f158v, L33 line 35, without printing the forms on this page. That second report supplies no graded three-letter observation here. Her f96r, WB726 example divides a word after two letters and falls below coverage. These are selected events in one manuscript. The Macregol split after *fle* supplies a measurable non-echo. The Copenhagen tear spans several lines on one sheet. [Thomson, printed p. 58](https://etheses.whiterose.ac.uk/id/eprint/12834/1/299595.pdf#page=80) · [Macregol, Copenhagen and the IVTFF convention](../literature/notes/HISTORICAL_DEFECTS_AND_IVTFF_2026-11-28.md)

The primary event would be three identical initial units in two different written runs. An exact whole-run repetition has its own category. Ordinary neighbors with a common prefix can give a positive observation without any restarted word. Synthetic common-prefix neighbors and an exact copy confirmed the distinction. IVTFF imposes separation at a drawing. That convention supplies neither a complete lexical word nor evidence of intention.


## Opportunity before outcomes

For eligible TRAIN and VAL P0/P1 writing, the frame parser returned only unit counts, break ranks and flags. It used the established compound-first grouping, including the four compound gallows and ch/sh. Ordinary comparisons were consecutive runs on an uninterrupted line of the same side and prose type, matched on both exact lengths, first/last role and position third. This holds the local repertoire available on that side fixed. The more permissive joint roster allows a different ordinary comparison in each witness for the same physical drawing break.

| Stage | Count |
|---|---:|
| All marked breaks, including short or uncertain, IT / ZL | 466 / 461 |
| Loci with both records present and a mark in at least one | 388 |
| Joint breaks with the same run count and gap ranks | 259 |
| Of these, uncertain line / short or invalid flank / usable lengths | 52 / 80 / 127 |
| Individual usable flank lengths, IT / ZL | 277 / 170 |
| Individual breaks with ordinary comparisons, IT / ZL | 38 / 20 |
| Same physical drawing break with ordinary comparisons in both | 15 on 13 sheets |
| Also requiring the very same ordinary pair in both | 11 on 10 sheets |
| Joint breaks with a potential right partner on a different sheet | 13 of 15 |

Swap availability matches the right length, prose type and position role in both witnesses. The failed support gate ends the test before comparing any real or swapped drawing openings. The roster preserves the individual and common-control locators. Frame · Layout extractor

## Controls and precision

The ordinary comparisons retain real local copying and ordinary shared prefixes. One of 20 distinct IT pairs and one of 17 ZL pairs gave a partial echo. None were whole repeats. Equal weighting of the 15 interruptions gave 1/15 in both witnesses. The hits occur on the same sheet. Resampling the 13 intact ordinary sheet summaries gave at least one echo in both witnesses in 64.7% of 50,000 samples. The occurrence of a shared prefix on its own is weak evidence.

With eleven one-event sheets and two two-event sheets we simulated a known ordinary rate of 1/15, perfect cross-witness agreement, within-sheet correlation 0.10 and equally weighted sheets. The alternative adds ten percentage points. A strict upper-tail cutoff fitted on 50,000 null replicates gave 3.82% false admissions on 50,000 new null replicates and 31.91% detection on 50,000 planted replicates. Monte Carlo standard error is at most 0.23 percentage points. An exact convolution of independent sheet totals yielded 3.71% and 31.64%. At ordinary rates of 1%, 5% and 10%, simulated power was 48.0%, 36.1% and 29.7%.

Even granting 15 independent events, a known ordinary rate of 1/15 and randomized use of the full 5% false-admission allowance, power reaches only 37.24%. Under those favorable assumptions 59 independent matched observations would be the first sample size to reach 80%. The observed 15 events cannot distinguish the planned excess with that precision. No registration or review packet issued. Controls and simulations · [Independent arithmetic and masking checks](../tests/test_drawing_echo_feasibility.py)

Thomson's University of Sheffield deposit is dated 1998, checked 1 December 2026, SHA-256 `47028660ff0d76c243929778a7b7b6da3f2c8b8ac782bdd527faeb7194aed96d`. Local research use. The deposit and scan were consulted for the cited page.
