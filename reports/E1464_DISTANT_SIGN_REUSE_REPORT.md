# E1464 — No established preference for signs already in the word

4 November 2026, cycle 78 block 4. `UNRESOLVED`, independent
`AUDIT_PASS`. Frozen in `eaa549e24d`.

## Plain-language account

We reused the matched pairs from the ending-assignment test.
For each recorded and swapped assignment, we counted how
many of the final two signs also occur earlier in the word.
We excluded the two signs immediately before the cut, which
the paired words already share. Repeated signs could match
only as many times as they actually appear. We compared a
rule that favors reuse, one that favors avoidance, and a
rule that gives both assignments equal odds.

Swapping changed the overlap in 44 ZL and 150 IT pairs.
The observed assignments had slightly less overlap than
equal odds predict in ZL and somewhat more in IT after
giving each physical group equal weight. Both ranges include
zero. Neither fixed weighting beat equal odds across both
transcriptions. The tested rules leave remote sign reuse
unresolved. The result concerns two-sign endings at a fixed
cut and offers no reading or intermediate breakthrough.

## Frozen results

Equal physical-group contrasts per overlap-variable pair,
with paired 95% ranges. Score contrasts use bits. The
overlap contrast uses matched-sign counts.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Observed overlap minus equal-odds mean | −.018627 [−.240196, +.201483] | +.105715 [−.038413, +.261190] |
| Reuse minus local | −.134880 [−.350774, +.079000] | −.045761 [−.183201, +.096755] |
| Avoidance minus local | −.097625 [−.329460, +.131188] | −.257191 [−.424235, −.100768] |
| Reuse minus avoidance | −.037255 [−.480392, +.402966] | +.211430 [−.076826, +.522379] |

Both witnesses meet the support gate of 40 variable pairs
in 12 physical groups. ZL has 20 observed-higher, 24
swapped-higher and 639 tied pairs across its 683 pairs. IT
has 73, 77 and 1,764 across 1,914 pairs. The variable pairs
span 17/26 groups. The pooled excess is −.022727/+.010000
matched signs per variable pair. Avoidance loses to equal
odds in IT at the tested strength. The direction and joint
score rules miss. No alternate strengths were fit.

The independent audit reconciled all source line identities,
lengths, roles, matched contexts and pair counts. It verified
overlap using explicit sign matching and normalized rational
assignment probabilities. Both sealed TRAIN passes closed.
No transcription frames or protected material were reopened.

## Next decision

Park ending-assignment variants. Screen a fixed shared-state
proposal for the literal `ch` and `sh` sequences. A common
continuation state predicts the same distribution of the
next within-word sign when the preceding context and position
match. A distinct-state rule predicts a gain from knowing
which sequence occurred. Retain the original output alphabet
and all compounds. Verify common support before scoring.
E008 concerns representation sensitivity and E1197 concerns
the sufficiency of compound-specific prediction. This would
test one concrete pooling rule, with physical identity and
any reading still open.

[Protocol](../experiments/E1464_DISTANT_SIGN_REUSE_PROTOCOL.md) · Closure
