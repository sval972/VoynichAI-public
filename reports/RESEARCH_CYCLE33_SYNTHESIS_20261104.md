# Cycle 33 — Locate the directional advantage and test complete spacing

## Plain language

The word model still predicted glyphs better in reverse after
giving both directions the first and last glyph pairs and the
line lengths. The simpler model's training counts at line edges
also affected how it scored interior glyphs. Shuffling interior
fitting breaks preserved the reverse advantage, while reducing
prediction accuracy in both directions.

The original fitting breaks substantially improved the probability
of the recorded complete spacing, mostly by placing breaks at the
right locations at a given count. The decoder still missed most
lines when all breaks were hidden. A separate comparison on 52
same-glyph lines with disputed spacing did not resolve whether
fitting to one transcription favors its own breaks.

## Six completed blocks

| Study | Evidence and decision |
| --- | --- |
| E1233 | Differences between training starts and ends influence the word-free model's interior scores. Group weighting matters. |
| E1234 | The pooled word model's reverse gain persists after exact endpoint and length conditioning. |
| E1235 | The reverse gain persists under one shuffled interior-cut fit. Original cuts improve absolute glyph prediction. |
| E1236 | Original cuts improve the complete spacing log score in both directions. The gain mostly concerns placement at fixed counts. |
| E1237 | Matched disputed masks leave the source-fit interaction unresolved. |
| E1238 | Original cuts improve exact complete masks, while all original fits miss the majority-recovery threshold. |

Retain the exact closed scopes, separate witnesses, exclusions and
adaptive TRAIN status. The tests support a reproducible spacing
constraint and limit what can be inferred from a reverse likelihood
advantage. They supply no historical segmentation, reading direction,
language inference or certified breakthrough. Keep protected data
closed. The next cycle begins with a fixed test of agreement between
directions against each direction's confidence at the same coverage.
That tests a candidate selection policy before spending independent
evidence. It does not justify a new candidate crib by itself.

See the [decoder report](E1238_COMPLETE_MASK_MAP_REPORT.md) and
[next decision](../experiments/20261104_CYCLE34_SELECTIVE_SPACING_DECISION.md).
