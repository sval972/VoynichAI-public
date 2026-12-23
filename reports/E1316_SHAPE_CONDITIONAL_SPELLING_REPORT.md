# E1316 — Leaf-specific spelling prediction survives exact word-length control

4 November 2026. Cycle 49 block 1. Freeze `771fedecfb`.
Outcome `LEAF_CONDITIONAL_SPELLING_ADVANTAGE`. Independent
`AUDIT_PASS`.

## Plain-language account

We asked whether one spelling profile per physical leaf
predicts better than one shared profile for a batch of leaves
when both models are told every observed word length. We used
archived probabilities for the written spellings and for their
length patterns. Dividing those probabilities gave each model's
spelling prediction after taking the lengths into account.
Both models used the same two profiles and prior. Only the
scope over which they shared a profile differed.

The leaf model improved prediction by about .323 bits per
word in both transcriptions. Each of the five folds favored
the leaf model in both views. By contrast, the length patterns
alone gave a small point advantage to the batch model. The
conditional spelling gain therefore remains after accounting
for word lengths under these exact models.

This is a bounded distinction between two predictors on reused
training material. The profiles were fitted using known Currier
annotations. The comparison leaves open whether a profile shared
by leaves with the same annotation would suffice. It also leaves
writing hand, subject, historical mechanism and meaning open.
No intermediate breakthrough is certified. Next assess whether
a cohort grouped by eligible recorded Currier annotations can
match leaf-specific prediction at the same supplied lengths.

## Frozen evidence

| EVA view | Lines / leaf groups | Noninitial words | Full spelling gain | Length-only gain | Conditional gain [95% range] |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 682 / 43 | 5,000 | +.32072 | −.00311 | +.32384 [+.14640, +.46999] |
| IT | 1,575 / 45 | 12,676 | +.32223 | −.00073 | +.32296 [+.14745, +.45516] |

Scores are pooled bits per noninitial word for LEAF minus
COHORT. The intervals use 2,000 paired physical-group draws
within the original folds. Each draw recomputes both mixture
likelihoods before forming the conditional quotient. Shape
group sums match the E1157 archived records. The conditional
gain is the difference between the full and length-only
contrasts on the same events and with the same priors.
Neither model receives the first word.

Nineteen owned checks and both metadata preflights passed.
The two paths processed 4,516 exact archived files per phase,
using only scalar fields in the scoring step. The output
digests agree. Producer 36.89 seconds, audit 5.49 seconds.
All 9,032 registered derived-output file passes closed.
See [the protocol](../experiments/E1316_SHAPE_CONDITIONAL_SPELLING_PROTOCOL.md)
and the exposure and closure record.
