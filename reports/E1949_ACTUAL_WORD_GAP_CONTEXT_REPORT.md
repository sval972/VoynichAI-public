# E1949 - Actual neighbors beat exchanged signs in IT, with no clear gain over grammar

## In plain language

The word grammar helps predict how the pieces on a page fit
together. This study added the sign across the next or previous
word gap. To check whether its actual location mattered, the
comparison gave the same fitted rule the same signs but moved
them among positions on the page with the same word lengths and
roles.

Using the actual signs helps in both IT directions compared
with the exchanged signs. The improvement in ZL is smaller.
Adding the actual signs to the existing grammar fails the
prespecified score criterion in all four panels. Too many
unfamiliar spellings and too few repeats remain. The comparison
therefore gives no reason to add this particular neighborhood
rule to the simpler grammar model for the next study.

## Frozen evidence

| Witness and fixed side | Actual over exchanged, bits/slot | Actual over grammar, bits/slot | Exact gap, Actual | Unfamiliar excess, Actual |
|---|---:|---:|---:|---:|
| ZL heads | +.01934 [.01256,.02618] | +.00243 [−.00527,.00977] | .551 | 51.661 |
| ZL tails | +.01259 [.00450,.02084] | −.00660 [−.01878,.00451] | 1.195 | 48.139 |
| IT heads | +.03067 [.02105,.04056] | +.00558 [−.00304,.01343] | 1.013 | 54.084 |
| IT tails | +.04136 [.03012,.05306] | +.01266 [.00498,.02023] | 1.125 | 52.402 |

All four contrasts against actual GRAMMAR alone miss the
positive .02 per-slot practical criterion. Three meet
practical equivalence. IT tails has a positive point and
range with the point below the practical cutoff, and the
upper end just exceeds the equivalence band. Comparing
ACTUAL against EXCHANGED clears the practical criterion
only in IT. EXCHANGED is worse than plain GRAMMAR at the
point everywhere. The contrast between true and exchanged
context thus does not establish a general gain over using
no edge adjustment.

The two rate readouts use the same denominators as E1948.
The exact observed-minus-generated gaps are per thousand
all-width cross-line pairs on the same page. The excess
unfamiliar forms are per thousand original word slots.
Both endpoints miss joint equivalence in every panel.
Near-repeat rates pass the diagnostic in the two tails-fixed
directions. All support gates pass with 1,847–7,449 varied
positions in 33–43 groups. Outcome ACTUAL_GAP_CONTEXT_OPEN.

## Verification and next step

Freeze e6c545b35e4352768d99b1ba1be1e1029654387c.
E1948 grammar fits, recorded counts and stock identities
reproduce. Both unchanged laws recover all 13,908 stored
cohort entries on 366 literal panel-pages. The two native
archives are byte-identical. The phases took 117.20 and
145.10 seconds below 216 MiB. Four exact E008 TRAIN and
compiled E1495 DFA passes closed, with no new protected
material, raw transcription, image or external grammar body.

This particular edge adjustment receives real fixed halves,
page stocks and word geometry. Related transcriptions and
reused TRAIN limit any robustness claim. The earlier findings
about relations across word gaps still stand at their own
scopes. No certified intermediate breakthrough, reading or
language identification. Next withhold the candidate page's
moving stock and see whether grammar still helps predict
words and match rates at the same supplied fixed halves.
[Protocol](../experiments/E1949_ACTUAL_WORD_GAP_CONTEXT_PROTOCOL.md) |
Closure.
