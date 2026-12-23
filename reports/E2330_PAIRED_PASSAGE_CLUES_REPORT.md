# Twelve paired verse clues identified the better passage assignment across two languages

## Plain-language account

We took two verses from a chapter and their Arabic and Latin renderings. The task was to pair them correctly. The two alternatives in the target language had exactly the same word count. The program had no dictionary, comparable spelling or word-by-word alignments. It knew which verses corresponded in another book. It could therefore ask whether words from a new verse tended to recur in the same clue passages on both sides.

| Book supplying clues → book tested | Language with equal-length alternatives | Choices / chapters | Correct with 12 clues | Correct with 96 clues | Scrambled clues, 12 / 96 |
|---|---|---:|---:|---:|---:|
| Genesis → Exodus | Arabic | 1,034 / 39 | 69.0% | 84.6% | 52.3% / 62.6% |
| Genesis → Exodus | Latin | 834 / 39 | 71.2% | 82.7% | 52.4% / 62.3% |
| Exodus → Genesis | Arabic | 1,409 / 47 | 69.2% | 85.0% | 52.1% / 61.3% |
| Exodus → Genesis | Latin | 1,053 / 47 | 66.6% | 84.9% | 51.2% / 63.2% |

Chance assignment is 50%. The actual table weights chapters equally and includes uninformative ties. Both clue budgets met the frozen requirement in every comparison. The smallest accuracy after omitting a chapter was 65.8% with twelve clues and 82.3% with 96. All eight upper randomization probabilities were at most .0079. Scrambling clue assignments within groups of similar target length leaves some genuine clues in place, and can retain coarse common structure. Its higher 96-clue accuracy illustrates why the comparison with scrambled clues matters.

This experiment shows what reliably paired, meaning-bearing passages can contribute when the scripts and words are kept separate. It assumes the two texts really are translations and that the new passage belongs among the two supplied alternatives. Knowing the documented verse identity does not yield any particular word meaning. Genesis and Exodus share translation traditions and vocabulary. Equal chapter verse numbering is a check on possible alignment, not a fresh editorial verification of every verse. There is no basis here for calling the Voynich manuscript biblical, Latin or Arabic.

Next use known physical identities in different Voynich transcriptions to ask a separate question. Are paired pages enough for a similar word-recurrence test when the transcriptions supply deliberately *different* training lines on each page?

## Reproducibility

Both roles used only the four E055 Genesis/Exodus FIT archives. All 1,442 eligible shared Genesis references and 1,175 Exodus references remained available, with no held passages used to choose clues. The numbered-chapter filters, ties, same-chapter alternatives, clue identities, full permutation summaries and provenance are saved in E2330. The initial artificial check with many duplicate clues attained perfect choice accuracy but failed the required advantage over its scrambled control. That result is preserved as a test alongside the successful sparse-clue and constant-vocabulary controls. Freeze `aba4d9428097626a4ad6b99f05c5f2f7a307d912`, independently checked summary SHA256 `41a4750840359eece6217a3cdcfcc0b96f61545b7187b134e140f72ceca26405`.
