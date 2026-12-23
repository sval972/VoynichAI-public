# E1466 — Which neighboring sign predicts ch versus sh?

Cycle 78 block 6. E1465 predicted the following sign after
pooling or distinguishing the patterns. Here the pattern
itself is the target. A preceding-context variant rule
predicts an advantage for LEFT over RIGHT. A following-
context variant rule predicts the reverse. A positional
rule uses neither sign. E1433 tested gallows-class transfer
and a different target population. A predictive direction
here does not identify the physical order of production.

Use only the exact phase-specific E1465 derived TRAIN
archive. Keep all original line and candidate identities,
including terminal and word-opening omissions. Admit only
occurrences with literal signs on both sides in the same
word. Retain the original role, capped offset and capped
remaining-length controls. Verify the original candidate,
terminal, supported, unfamiliar and witness totals, but use
no old score or continuation-fit probability as a feature.

All models predict sh versus ch with the same binary output.
Fit on the other physical folds. Start with a pooled
Jeffreys probability for sh, then shrink the position-and-
role row to it with 16 pseudo-observations. BASE uses this
row. LEFT and RIGHT each add their single literal sign to
that row with 16 pseudo-observations from BASE. Fit all
two-sided targets. Score a common mask only where each of
the held target's left and right cue rows has at least six
fitting examples. Require at least 120 supported targets,
15 physical groups and at least 25 examples of each pattern
per witness. If either fails, preserve support without
joint scores.

Equal-group bits per supported target with paired 2,000
group resamples, seeds 1466000/1466001. LEFT or RIGHT wins
only if it beats both rivals by >.01 with positive lower
bounds in both witnesses. BASE wins by the same rule. If
both cues beat BASE by that rule without a directional win,
record BOTH_USEFUL. If all three paired ranges are within
±.01 in both witnesses record SMALL_GAPS. Otherwise
UNRESOLVED. Report all three contrasts, ties, and actual
support and coverage. These are conditional predictions in
reused TRAIN transcriptions, without a reading or physical
allography conclusion.

Two exact derived numeric TRAIN passes only. No frame, raw,
image, external, protected or earlier nested runners. Audit
subtractive counts, rational Bernoulli forecasts, independent
target reconciliation and alternate group draws. Owned tests
include reflected cues, normalization and output envelope.
90 seconds and 4 MiB per phase. Preserve original failures
and retire unused passes. Complete the cycle review.
