# E2177. Uniform selection of a changing sign position loses in both transcriptions

## Plain-language summary

We examined words that returned after a short interruption with
exactly one different symbol. We gave each model the earlier
word and the fact that one symbol changed. The models agreed
on how to choose a replacement symbol once its position was
given. They differed in which position they expected to change.
The model that chose equally among all positions where a change
was possible predicted the observed words worse in both
transcriptions. The two models that take spelling probabilities
into account were harder to separate.

This narrows what a spelling-change rule can do. It leaves
open which rule selects the changed sign and how often a change
should occur. The next comparison will supply the actual site
to test how the different spelling laws predict its new sign.

## Frozen results

Use the original E2172 page and word roles. The first and
third word in a three-slot window have equal typed width,
initial q and terminal y flags, with a different middle shape.
Only actual distinct one-symbol outcomes enter the conditional
forecast. The two original witnesses have 64/170 such outcomes.
There are 64/165 active outcomes in 21/31 physical groups,
with at least two legal sites and different predicted site
probabilities. Both use the original independent fitting folds.

| Conditional score contrast | ZL bits and group interval | IT bits and group interval |
| --- | --- | --- |
| Uniform legal site minus fresh variant mass | −1.315 [−1.569, −1.009], negative | −0.749 [−1.106, −0.262], negative |
| Uniform legal site minus one-step redraw | −1.057 [−1.253, −0.856], negative | −0.646 [−0.922, −0.222], negative |
| One-step redraw minus fresh variant mass | −0.259 [−0.387, −0.121], negative | −0.104 [−0.215, 0.017], open |

The result is OPEN_OR_MIXED because no arm wins both of its
comparisons in both transcriptions. Uniform selection loses
all four comparisons. The within-line controls show the same
overall direction. The unfamiliar active samples are only
2 and 8 outcomes. They cannot determine whether the differences
hold for spellings outside the fitted vocabulary.

## Interpretation and custody

Fresh mass weights a site by the total probability of words
available there. The one-step model starts with equal site
selection, then conditions on a successful change, which also
weights its resulting sites. The explicit uniform legal-site
law instead assigns all feasible changed sites equal probability.
The result rules against that specification at fixed event
and sign distribution. Structural evidence about slot allocation
remains distinct from an inferred writing operation, meaning
or certified intermediate breakthrough.

Both independent phases read exact strict E008 once. The
auditor constructed legal replacements independently, and
all site and word probabilities agreed to within 1.60 × 10⁻¹⁴.
The independent emitted evidence check reconstructed the
candidate allocations, full word scores, cutoffs and group
inference. Both phases completed in about 24 seconds and
closed their precise scopes. No protected data entered.

[Protocol](../experiments/E2177_INTERRUPTED_EDIT_SITE_PROTOCOL.md) ·
Closure
