# Cycle 31 — Does the stronger spelling model locate individual spaces?

E1204 showed that AGE_SEP raises the probability of the recorded
whole-space mask on average given the glyph stream and word count.
E1205 hid the count and found a better marginal glyph score. A model
can assign more probability to a recorded joint mask while changing
the uncertainty of individual spaces in a different way. That leaves
an operational question for any later reader: does the positional
spelling law improve predictions of where each boundary occurs?

## Selected comparison

Use the E1204 cohort, first word and exact tail word count. Hide all
internal tail spaces. Reuse the unchanged E1204 POOLED_FULL and
AGE_SEP models and the same stop law. Sum over every compatible
segmentation and obtain each gap's marginal probability of a space.
Compare proper binary log scores of the recorded cuts on every
internal gap, with original physical groups and matching inputs.
Include a uniform placement reference at the same word count.
The full-mask score and the sum of marginal space probabilities
serve as exact accounting checks, with no selection of a best mask.

If position information improves recoverable boundary locations,
AGE_SEP should beat the pooled pair model at the individual-gap
endpoint as well. If its whole-mask gain reflects joint configuration
without materially better individual forecasts, that gap-score
gain may fail. Neither outcome proves how the original ink should
be segmented. Grouped glyph formation and training use the recorded
units, and the supplied word count makes this an intermediate test.

Use a bounded forward/backward calculation, exact original TRAIN
frame and numeric archives, and freeze the endpoint, support and
margin before any new read. Qualify all-cut enumeration and exact
posterior mass, including forced cuts and absent possibilities.
No E1204 or E1205 rerun, new annotation, protected access, or source
expansion. A future hidden-count gap calculation is separate and
depends on the result here. The label/prose comparison remains
closed at its original support gate. This decision opens no payload.
