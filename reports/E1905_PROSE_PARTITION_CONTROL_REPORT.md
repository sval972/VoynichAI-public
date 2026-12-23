# E1905 - Spelling forecasts the complete word divisions better in both prose controls

## In plain language

We hid all the spaces in groups of seven consecutive words from
known Latin and English prose. A model that learned how letters
occur within words gave higher probabilities to the correct
divisions than a model that used only signs facing a cut.
The facing signs still improved on a model based on word widths.
The Voynich point estimates go in the other direction for the
spelling comparison. This makes the relative strength of the
facing-sign cue worth explaining. These are two prose editions
with artificial windows, so the result does not isolate a writing
system, document layout or language as the cause. Next separate
the signs before and after a proposed cut to see whether one side
can explain the manuscript result under the same complete-line law.

## Frozen outcome

**PROSE_PARTITION_SPELL_BOTH**, freeze
`6bc64ffa574b2feaf72852e0a2aad01528bd500c`. The 1,779 Latin
paragraphs supplied 12,657 possible windows and all 22 FIT books
qualified. The 807 English paragraphs supplied 5,304 possible
windows and 158 of 196 FIT entries qualified. Each selected
panel scored 264 windows across 22 original source groups.
Each of five fits per source used exactly 256 other-group
windows, 1,792 words. The scoring model received the continuous
string and its common three-word minimum. It never received
the actual cuts or count of seven.

| Model | Latin bits/word | English bits/word | Latin exact | English exact |
|---|---:|---:|---:|---:|
| WIDTH | -3.01888 | -2.55858 | 0.00% | 0.00% |
| EDGE | -2.37781 | -1.92763 | 0.00% | 1.14% |
| SPELL | -1.85176 | -.70865 | 8.33% | 51.14% |
| AUG | -1.86706 | -.71876 | 10.23% | 51.52% |

EDGE minus SPELL is -.52605 [-.68284, -.39436] in Latin
and -1.21898 [-1.37581, -1.06287] in English. The least
negative single-group deletions are -.47840 and -1.18541.
Both pass the prespecified .025-bit rule. EDGE improves on WIDTH
by .64107 [.57751, .70461] and .63095 [.59093, .67217].
Scores and group intervals treat the frozen group estimates as
inputs. AUG has slightly higher exact recovery than SPELL in
both sources and lower complete scores. Exact recovery was
descriptive.

For context, E1900's EDGE minus SPELL points are +.31697 ZL
and +.11590 IT bits per original word. IT score uncertainty and
exact recovery qualify that comparison. E1905 establishes that
an advantage for facing signs is not a necessary consequence of
removing recorded spaces. Differences in representation, source
style, fitting size and windows versus manuscript lines remain.
The missing matched historical contrast from E1904 remains open.
This is an audited calibration result under existing model
families, below the intermediate-breakthrough standard.

## Verification and closure

AUDIT_PASS, maximum difference 2.66e-15. Verified all ordered
source journals, output hashes, source counts, fit budgets and
held group assignments. Producer 22.3 seconds, auditor 36.0,
both under 93 MiB. The four exact E087 FIT passes are closed.
No protected text, raw source, E008, E013 or image access.
[Protocol](../experiments/E1905_PROSE_PARTITION_CONTROL_PROTOCOL.md) |
Closure |
[Voynich context](E1900_FULL_EDITORIAL_SEGMENTATION_REPORT.md)
