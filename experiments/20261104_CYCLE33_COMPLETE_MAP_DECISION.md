# Cycle 33 — Can the model recover every break in an unspaced line?

E1227 tested exact mask recovery with the first word supplied.
E1228 removed that input for the likelihood comparison. E1236
found a large relative gain in the probability of the complete
recorded masks under the original fits, mostly within counts.
E1237 left witness-specific cut preferences unresolved on the
52 disputed same-string lines. None measures whether the top
complete mask agrees with the record when no break is supplied.

| Candidate | Distinguishing predictions | Decision |
| --- | --- | --- |
| Exact fully unspaced maximum-posterior decoding under the original and shuffled fits | A usable cut constraint should translate into high exact recovery, while a weakly concentrated posterior can improve the recorded mask's probability without putting it first. | Select. Provides an absolute recovery baseline and a test of how much actual inference the fitting cuts buy. |
| Relax the paired-witness support rules or add another spacing subset | More pairs may change the score contrast. | Park. E1237 passed support and remained unresolved. A new subset does not answer the absolute recovery question. |
| Rank language hypotheses based on the segmentation scores | A candidate language might reproduce some effects. | Park until a candidate encoding predicts something beyond the generic spacing signals. |

Use the fixed E1236 original and shuffled pooled models in both
directions. Extend E1227's exact best and runner-up paths to
include the opening word with its original averaged context.
Use the E1205 shared prior to integrate counts for all lines on
each leaf, never providing a recorded count or break. Maximize
the marginal posterior of one line's complete mask. Reflect
reverse predictions back into recorded coordinates for scoring.
Treat numerical ties as ambiguity. Verify the unrestricted
scores against E1236 and trace each winning path independently.

Freeze an absolute exact-recovery threshold and a minimum
original-over-control improvement across both directions and
witnesses. Report first-cut, count and exact-mask recovery
separately. The decoder's target is recorded TRAIN spacing.
Recovery does not determine physical segmentation or meaning.
Use exact derived TRAIN frames and sealed numeric results. This
packet opens no study input.
