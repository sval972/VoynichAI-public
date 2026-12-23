# E1873 - Forward mixed spelling on reused pages

## In plain language

The mixed model predicted unfamiliar endings even when it had to
predict the width. We checked whether that gain carried to the exact
previously used pages authorized for this test. Each model was fitted
on TRAIN and sealed before either reused transcription was read.

The mixture beat plain spelling and the fragment-only forecast in
both transcriptions. It also beat the whole-word forecast in IT, with
an uncertain gain in ZL. The joint forecast rule missed. A model that
learns the widths separately still had better novel-ending scores.
The simulations produced too few unfamiliar endings with a possible
whole-word split. The reused pages have already been evaluated in
earlier studies. The next TRAIN question about orientation was fixed
before this test and uses none of these results.

## Frozen evidence

**REUSED_FORWARD_MIX_OPEN**. All 17 groups contribute per witness.
ZL has 307 endings across 34 pages and IT 702 across 33 pages.
The final record mask excludes f49v in IT and f57 throughout.
There are 99 and 193 novel finals across all 17 groups in each view.
Equal physical-group means and 2,000 group resamples. The forecast receives the final role, with the recorded word
width evaluated as part of the outcome.

| Novel-final contrast | ZL bits per ending [range] | IT bits per ending [range] |
|---|---:|---:|
| MIX minus BASE | +2.20434 [1.34183,3.15914] | +1.23809 [.91490,1.54530] |
| MIX minus EDGE | +.81243 [.30905,1.42097] | +.31021 [.09421,.54292] |
| MIX minus WHOLE | +.39820 [-.10631,.99234] | +.33488 [.11348,.58618] |
| MIX minus COND | -.26878 [-.49329,-.08014] | -.24134 [-.41151,-.04277] |

Both forward width-only comparisons against COND pass the -.05
criterion. Complete novel-final comparisons miss it. Both full
TRAIN fits select .125 for every forward model and .25 for COND.
MIX all-final gains over BASE are +.75499 and +.33631 bits.

| Witness | Observed novel-final rate | MIX median | Observed split among novel finals | MIX median |
|---|---:|---:|---:|---:|
| ZL | .36125 | .31735 | .65714 | .38734 |
| IT | .29383 | .24188 | .67968 | .50582 |

Both mean-width checks pass. ZL passes long widths and novelty
but misses short widths and splits. IT misses both width tails,
novelty and split rates. No model passes all generation checks
in both. The score and simulation outcomes concern this reused
roster and do not identify original boundaries or meanings.

## Audit and closure

Independent AUDIT_PASS, maximum difference 1.55e-15. The journal
and fit hash verify TRAIN fit before either reused ledger in each
phase. Both TRAIN and all four reused passes closed. No raw text,
images, STA, other VAL, FINAL or provider TEST. Outputs remain
VAL_EXPOSED_NEVER_TRAIN_DESIGN. The [protocol](../experiments/E1873_REUSED_FORWARD_MIX_PROTOCOL.md)
and closure retain exact
source and acceptance identities and both sets of decision endpoints.
