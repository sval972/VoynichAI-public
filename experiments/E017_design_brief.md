# E017 design brief: matched held-out boundary prediction

Proposed after E015's reference sensitivity and the methodological review during E016. Draft only; choose/freeze the numerical design after the E016 result and preservation checkpoint. No predictive experiment has been executed under this draft.

## Plain-language explanation

A different check is to ask whether the end of one word helps predict the beginning of the next on pages excluded from fitting. This tests a specific usable pattern instead of relying only on how an in-sample score changes after scrambling. Give the historical and Voynich controls the same training and evaluation budgets, and keep the predictors deliberately small.

## Candidate design to freeze next

Reuse E015 source-contiguous four-word windows and all fixed unit alternatives. Separate native folio groups using the existing five development folds; create a deterministic, recorded historical page-event partition. Predeclare minimum windows per fitting/evaluation fold and equal sample budgets before inspecting support. Fail unsupported views rather than quietly reduce budgets. No main Voynich validation/test use.

Use fixed frequency, coarse length/window-position, and preceding-ending predictors, with smoothing borrowed unchanged from the established model round. This is an equal-budget source comparison of a restricted boundary effect, not a new context-depth search or full character-language model. Vocabulary must come from fitting data only; define an explicit positive-probability unseen outcome and report its coverage plus a preregistered known-outcome sensitivity.

Keep identical source-window draws across paired levels/units. Save all counts, probabilities, paired excluded-group score gains, context support, complexity and sample indices. A log-score gain measures performance of those particular fitted predictors; the [methodological note](../literature/notes/E016_reference_methods.md) derives why it is not automatically true mutual information or a causal effect. Unequal alphabet/model difficulty remains even at equal nominal budgets.

Consider fixed synthetic independence and known-coupling controls at two alphabet sizes to check whether this procedure can recover a known signal with the chosen data budget. Freeze these controls rather than selecting favorable outcomes. Scientific tests and independent probability reconstruction precede interpretation. Preserve all negative results and limitations. No new source, Azure or GPU should be needed. Report plainly whether the ending context helps out-of-fitting-page prediction and what remains untested about semantics and translation.

