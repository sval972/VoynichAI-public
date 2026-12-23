# E1652 — Exact mask expectations stopped at decimal serialization

## Plain-language account

We prepared three models of the positions occupied by i or e.
Two shared the same probabilities at every individual position
and at every adjacent pair, so a prediction difference would
come from longer structure. The invented checks verified that
match. In the training run an exact fraction grew beyond
Python's decimal conversion limit while saving the geometry
summary. The audit did not start. No model score or rate
comparison is assessable from this execution.

The original checkpoint and failure are preserved. Next test
a distinct premise about the distribution of separated
stretches given the number of occupied positions. The new
comparison can use bounded counts and positive finite
probabilities without pooling giant exact fractions.

## Original closure

Freeze `4536dd1164`. The producer read the exact E008 TRAIN
archive once, saved the support stage, and stopped at the
4,300-decimal-digit conversion limit. The small owned check
did not exercise that representation size. The failed
serialization happened in the first view before a complete
producer archive or view checkpoint. The auditor pass was
retired. No partial score, native retry or changed decimal
limit. No protected, raw, image or outside access.
Closure
and [protocol](../experiments/E1652_STRETCH_MASK_PROTOCOL.md).
