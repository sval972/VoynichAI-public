# E1869 - A fixed mixture improves unfamiliar-ending forecasts

## In plain language

Some unfamiliar endings resemble combinations of complete words.
Others are better predicted by fragments of longer spellings.
We combined both methods in a single forecast with an equal chance
of choosing either method. It received the ending width, but no
information about whether the observed ending could split.

The mixture forecast unfamiliar endings better than either method
alone in both transcriptions. It also reproduced how often unfamiliar
words end lines. It matched both generation checks in ZL, but in IT
it produced too few unfamiliar endings with a familiar-word split.
This gives a stronger spelling forecast while leaving an important
feature unexplained. Next compare the same forecast on unfamiliar
final and body words of the same width to see whether the gain is
specific to the end of the line.

## Frozen evidence

**MIXED_EDGE_FUSION_FORECAST_ONLY**. Support passed in both views.
The two-piece branches share exactly the same cut law. Equal group
weights, 2,000 group draws, bits per original ending.

| Novel-final contrast | ZL [range] | IT [range] |
|---|---:|---:|
| MIX minus BASE | +2.16310 [1.45048,2.91822] | +2.13795 [1.66067,2.66232] |
| MIX minus WHOLE | +.97383 [.47264,1.59483] | +.72829 [.50689,.96496] |
| MIX minus EDGE | +.51568 [.20956,.86127] | +.62167 [.39135,.86640] |

All required novel-final deletions and all-final guardrails pass.
The all-final gains over BASE are +.73277 and +.61020 bits.
MIX and EDGE chose .25 in every fold, and WHOLE chose .125.
The equal mixture thus assigns .125 to each branch and .75 to BASE.
Every model tuned one rate. The target's decomposition status was
used only for reporting the split strata after fitting.

MIX beats both on the with-split stratum. Without a complete split
it beats WHOLE by +1.54663 and +1.55160 bits and trails EDGE by
.35658 and .41117. That tradeoff remains when the complete score
improves overall. The mixed branch remains conditional on width.

| Witness | Novel final observed / MIX median | Complete split among novel observed / MIX median |
|---|---:|---:|
| ZL | .38458 / .38213 | .48653 / .47104 |
| IT | .31138 / .32619 | .59705 / .53027 |

The IT split rate is inside the simulated extremes but its median
misses the .05 tolerance. The forecast cannot establish native
cuts or how the writer generated them. The later role study tests
a different claim about the position of the spelling benefit.

## Audit and scope

Independent AUDIT_PASS, maximum difference 1.78e-15. Producer
21.5 seconds and auditor 18.8. The first invented run found a
stale model reference in the held-fold runner. It is preserved
and both invented phases passed before freeze after correction.
Both exact E008 TRAIN passes closed. No protected, historical,
raw, images or outside access.
[Protocol](../experiments/E1869_MIXED_WHOLE_AND_EDGE_PROTOCOL.md) and
closure.
