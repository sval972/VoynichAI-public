# E1214 — Complete-word comparison stopped at an invalid state check

## Plain language

The study was intended to test whether the earlier word-end advantage
improves prediction of a whole word, including its length. Both models
would use the same probability of each word length. They would then
predict the glyphs differently at the positions tested before.

The run stopped before scoring a word. A check assumed every internal
state had positive probability, but the existing model assigns zero
probability to a state with two consecutive spaces. The invented test
model did not include this impossible state. The failure leaves the
complete-word question unassessed. The separate finding on matched
interior glyphs in E1213 remains verified. The next question is whether
that conditional finding carries to the already evaluated leaves under
the existing, narrow validation authorization.

## Failure and closure

Freeze `b0caefdd92`. The producer hit the positivity assertion in
`length_factors` at the first ZL fold before scoring or writing a result.
The original traceback and failure receipt are preserved. The code's
assertion applies to the full address matrix, while E1192 sets the
double-space emission row to zero. That row alone is sufficient to cause
the failure. Its failure was not represented in the four passing
synthetic checks, which used strictly positive emission arrays.

Four producer passes were consumed, one E1165 TRAIN frame and three
numeric outputs. The four remaining producer and eight auditor passes
are retired unopened. No effect, replay, protected access, or retry.
The exact E1214 comparison remains closed. A future repair would need to
check normalization on reachable addresses and cover the structural-zero
row in its fixture, with any reopening separately documented and authorized.
See the [protocol](../experiments/E1214_LENGTH_CHARGED_END_CLOCK_PROTOCOL.md)
and closure.
