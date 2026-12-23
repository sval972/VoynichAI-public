_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1342 — The preceding ending does not clear the second-glyph gain criterion

4 November 2026. Cycle 54 block 2. Freeze `f8918db746`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

Earlier experiments found an association between a word ending in y
and the next word starting with q. We asked whether the ending still
helps predict the next word's second glyph once its first glyph is
known. A second comparison used the ending two words back. All three
predictions used the same lengths, line position and spelling counts.

The immediate ending made little difference on average. The estimated
gain relative to the baseline was slightly negative in ZL and slightly
positive in IT. Neither reading met the preset improvement threshold.
The uncertainty ranges also failed the joint criterion for declaring
both ending cues practically equivalent to the baseline. Both readings
had enough examples. This leaves the tested continuation unresolved
and gives no positive evidence that the cue extends past the first glyph.

The analysis uses one binary cue, one estimator and recorded boundaries
from two related readings of the same manuscript. A mechanism could
act on whole spellings while having little effect on this particular
glyph. Next screen a distinct joint prediction about word reuse. If
prior work permits it, compare recurrence from donors that share the
recipient's preceding ending class against donors of the same length
and initial glyph with context ignored. First check E1282, E1283, E1336
and E1176 for duplication and require support before scoring. This
result establishes no reading or intermediate breakthrough.

## Frozen evidence

Equal-group mean gain in bits per target, with central 95% ranges.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Immediate minus baseline | −.004081 [−.011891, .003145] | +.002816 [−.003024, .009224] |
| Two back minus baseline | −.009135 [−.018760, −.000710] | −.005546 [−.018793, .003018] |
| Immediate minus two back | +.005054 [−.005084, .015463] | +.008363 [−.003692, .026319] |

All 4,196 ZL and 10,157 IT eligible targets in 42 and 44 groups were
scored. The support gate counted 3,671 and 9,430 targets with both
cue rows seen at least five times out of fold. Discordant cues with
distinct forecasts occurred at 1,676 and 4,260 supported targets
in 39 and 43 groups. The ledgers retain 12 and 108 excluded lines
and 51 and 142 excluded target positions, respectively.

## Verification and closure

Thirty-eight focused checks passed, including a complete invented
experiment and list/tuple projection fixtures. The audit reconstructed
the features, verified the shared pooled marginal with exact rational
arithmetic, and reproduced the paired scores and resamples. All
14,353 eligible source positions matched between ledger and score
records. Producer and audit took 5.73 and 16.23 seconds. Both compressed
packets total 2,443,207 bytes. Four derived TRAIN passes closed. No
and 50% remaining. The secondary window was unavailable.
