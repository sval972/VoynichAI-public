# E1865 - Does the last word compensate for the rest of a line?

## Decision and evidence

E1863 showed that free component draws produce line endings that
are too long. A separate width law improves the forecast. E1359
found that overall sign extent explained most of an earlier full-line
gain. E1569 isolates residual order at fixed lengths. Neither tests
whether an ending's width compensates for the rest of its line.
E1851 distinguishes marked and ordinary junction novelty, without
recorded physical line spans. Test a prediction of a shared written
span versus independent widths or positively associated line styles.

Select a matched width-allocation challenge. Park a new forward fusion
law until it has evidence for an explicit width control. Park more
local donor variants. E1864 tests immediate and diffuse same-line
donors, and the selected question uses a different observable.

Exact SHA history lookup for E008 misses bounded coverage. Reconciled
with E008, E1851, E1859 and E1863. One exact derived E008 TRAIN pass
per phase, both strict witnesses and both EVA and STA1 representations.
No source images, raw, protected, prior result payload, or outside data.

## Pair task

Within each witness, pair all two distinct strict lines on the same
page with the same noninitial slot count of at least three. Keep
loci, page, physical group and fold fixed. For a given slot, supply
the two widths without assignment and both lines' total widths
excluding the first word and that slot. Compare which of the two
assignments was recorded. The compensating assignment gives the
shorter slot to the longer remainder. This minimizes the squared
difference between reconstructed line totals. No actual total width
including the query slot is supplied to a forecast.

Compare final and penultimate roles using exactly the same pairs.
Require unequal query widths and unequal remainder totals for each
role in both EVA and STA1. Report all pre-mask and tied counts by
witness. A separate case for the penultimate role uses the observed
final width as context. Do not read either map as a physical width.

## Frozen predictions and scoring

An exchangeable assignment predicts half compensating. A shared
line span predicts compensation for both slots. A final-specific
constraint predicts a greater compensating fraction at the final
slot. A shared long-word style could predict reinforcement instead.
Fit probabilities outside each held physical fold using equal
physical-group means, with four equivalent neutral groups in the
estimate. Fit one pooled probability for both roles and a separate
probability for each. Score binary assignments against chance and
the pooled model. Average the correlated pairs first within page,
then within physical group. No pair is a separate resampling unit.

Use the same informative pairs in the two maps of each witness.
Support at least 12 physical groups, 15 pages and 120 pairs in
each witness. Use 2,000 group resamples and every single-group
deletion. Fixed seeds 1865000 plus 100 times view index plus
contrast index. Compensation for either slot requires a full and
every deletion fraction more than .05 above half, and positive
lower group endpoint, in all four views. Also require held gain
over chance above .015 bits in full and all deletions with lower
endpoint above zero. Report opposite-direction reinforcement with
the symmetric fraction rule and the same forecast criterion.
Final-specific compensation additionally requires final-minus-
penultimate fraction above .05 in full and each deletion and
positive lower endpoint, plus role-specific held gain over the
pooled model greater than .005 bits in the full, deletions and
with lower endpoint above zero, in all views. Other outcomes are
open or unassessable. Report all effects and separate roles.

Verify rank and direct squared-difference calculations on invented
pairs, exact pair masks, fold isolation, matched controls and both
owned producer and auditor phases. Save each evaluated view.
Expected under 45 seconds per local phase, hard 180 seconds,
512 MiB and 16 MiB output. No native retries. A conditional
width allocation result is a transcription-level constraint and
cannot identify spacing, physical width, language or meaning.
