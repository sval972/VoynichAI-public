# E1901 - Fitted whole words lower the full-partition score

## In plain language

We hid every space in held Voynich lines. One model used facing
signs to propose breaks. A second used learned spelling patterns.
A third also favored complete spellings it had seen on other
pages, while still allowing unfamiliar words.

Adding the familiar spellings did not improve recovery of whole
lines. It gave lower probabilities to the recorded segmentation
in both transcriptions. The loss was largest on lines with many
unfamiliar words. This helps explain why a list of plausible
known words is insufficient for the full-line task. The next
question is whether the stronger edge-sign cue transfers between
the two transcriptions when they agree on the held recorded cuts.

## Frozen evidence

All 682 ZL lines in 43 groups and 1,575 IT lines in 45 groups
match the E1900 full-line geometry and word counts. Both baselines
reproduce exactly, including every physical group score and
count. Competing models receive the same width law, line
continuation weights and minimum of three words. Original
counts, widths and breaks are hidden.

| Model | ZL bits per original word | IT bits per original word | ZL exact lines | IT exact lines |
|---|---:|---:|---:|---:|
| EDGE | -.74719 | -.87621 | 34.30% | 23.51% |
| SPELL | -1.06416 | -.99211 | 32.89% | 27.20% |
| LEX | -1.20387 | -1.14709 | 31.78% | 26.91% |

| LEX contrast | ZL score gain [interval] | IT score gain [interval] |
|---|---:|---:|
| Against SPELL | -.13972 [-.17707,-.10508] | -.15498 [-.19947,-.12178] |
| Against EDGE | -.45669 [-.64596,-.30332] | -.27088 [-.37566,-.16384] |

Physical groups have equal weight. The IT exact recovery
increase of +.03400 against EDGE passes that endpoint
alone. LEX scores worse than both reference laws on the
complete recorded partition in both witnesses. The frozen
outcome is **LEXICAL_EDITORIAL_SEGMENTATION_OPEN**.

The diagnostics contain 570 majority-familiar and 112
other ZL lines and 1,430 and 145 IT lines. LEX minus SPELL
is -.09443 and -.11730 bits in the majority-familiar panels,
and -.30601 and -.38025 in the other panels. These
diagnostics use labels that were hidden from every model,
and the groups supporting the panels differ. They cannot
establish that familiarity causes the difference.

This result concerns one fitted whole-word smoothing rule
and editorial partitions of the same manuscript material.
It supplies no word meanings or physical boundary reading.

## Audit and closure

Independent AUDIT_PASS with maximum difference 1.07e-14.
Producer 83.9 seconds, auditor 96.2, both below 136 MiB.
Verified exact journals, outputs, and identical E1900 baselines.
Both TRAIN passes closed. No protected source entered.
[Protocol](../experiments/E1901_LEXICAL_EDITORIAL_SEGMENTATION_PROTOCOL.md)
and closure.
