# E1861 - Whole-word fusion forecasts on reused pages

## In plain language

The test asked whether a training-only model that sometimes joins familiar
words forecasts unfamiliar line endings on pages used in earlier studies.
It compared that model with a spelling model and a model that can join only
word sequences already seen together. The model received the recorded
word widths and positions. Each transcription was evaluated separately.

Joining familiar words improved forecasts in both transcriptions. It also
reproduced how often unfamiliar words end lines. When asked to generate
words on the same layouts, all three models produced too few neighbors
whose spellings differ by one edit and too few exact repeats across line
positions. The pages have a history of repeated evaluation. These findings
support the forecast on this roster and leave the actual origin of the
words and their boundaries unresolved. The next TRAIN test combines the
fusion forecast with a local rule for similar neighbors. That test was
chosen and documented before these reused pages were read.

## Frozen comparisons

| EVA witness | Eligible pages | Novel finals and groups | FUSE minus BASE on novel finals | FUSE minus SEQUENCE on novel finals | FUSE minus BASE on all words |
|---|---:|---:|---:|---:|---:|
| ZL | 34 | 99 across 17 | +2.2084 [1.3235, 3.1960] | +2.2084 [1.3531, 3.2165] | +0.1545 |
| IT | 33 | 193 across 17 | +1.2178 [0.8580, 1.5883] | +1.2178 [0.8467, 1.5891] | +0.0576 |

The table uses bits per word, equal physical-group weighting, and the
frozen group resampling ranges. All single-group deletions pass the
frozen novel-final rule. The TRAIN fits selected weight 0.125 for FUSE
and zero for SEQUENCE in both witnesses, so SEQUENCE equals BASE in this
transport. All-final gains against either were +0.7537 and +0.3288 bits.

| Witness | Observed novel final | FUSE median | Observed adjacent edit | FUSE median | Observed cross-role exact | FUSE median |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 36.13% | 35.78% | 2.81% | 1.67% | 0.701% | 0.273% |
| IT | 29.38% | 28.33% | 3.11% | 1.88% | 0.594% | 0.325% |

FUSE alone passes novel-final calibration in both witnesses. The ZL
observed adjacent-edit rate lies within its simulated extreme range but
fails the frozen median-distance rule. No model passes joint generation.
The independent numerical audit passed with maximum difference
3.55e-15. Both phases took about 16 seconds each.

## Exposure and next action

The [protocol](../experiments/E1861_REUSED_COMPLETE_FUSION_PROTOCOL.md)
restricts the study to the exact two derived EVA ledgers under standing
authority. Both TRAIN fits were finalized before either phase read the
reused ledgers. All 17 named groups contributed in each witness. IT
had no eligible recorded line on f49v. No f57, raw text, image, other VAL,
STA, FINAL or provider TEST entered. Two exact TRAIN and four reused
passes are closed. The closure
records hashes, eligibility, fit receipts and all decision endpoints.
Reused evidence remains VAL_EXPOSED_NEVER_TRAIN_DESIGN. The preselected
next comparison uses E1752 and E1859 TRAIN evidence only.
