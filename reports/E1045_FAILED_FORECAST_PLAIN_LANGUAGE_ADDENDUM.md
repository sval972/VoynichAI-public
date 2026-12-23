# E1045 — Group-invariant features passed their control; prediction failed its gate

**Question.** Could the fixed representation read at least half the provided
answers across writer labels while beating a fixed wrong-label assignment?

**Approach.** Evaluate every declared training query with one frozen representation
and nearest-template rule. Exclude the query's writer label from the candidate
pool, retain all tied minima and abstentions, and check the entire computation
with separate exact implementations. No source character/feature/image was shown.

**Findings.** The primary forecast was False. Of7760queries,3434were correct,
3483wrong and843abstained under supplied labels. The half-correct threshold was
3880, so3434did not meet it. The fixed wrong-label control had75correct,
6842wrong and the same843abstentions. Beating that control did not rescue the
failed half-correct condition. All7760queries remain in the denominator.

There were7730supported and30zero-extent unsupported queries; the latter abstained
under the frozen rule. Preflight covered112746240logical cell tests and60217600
logical query/candidate pairs, including pruned/excluded pairs. Full preflight,
feature and prediction ledgers agreed and inputs remained unchanged. The secondary
forecast was True: both generated witnesses uniquely matched the original header
and had the same supported feature plane. The guarded actual run ended normally
after313.45seconds, within its registered bounds.

**Limitations.** Group invariance is not predictive sufficiency. This failure
does not tell us by itself whether equal feature planes erase different labels,
or whether the nearest-template decision rule fails despite distinguishable
planes. Writer numbers and answers are provided labels, not authenticated physical
truth. Reused TRAIN development is not unseen-data confirmation. The model does
not measure pigment, physical strokes, native glyphs, a language or a cipher key.
The secondary control does not turn the failed primary into success. No alternate
denominator, favorable subset, tie rule, grid, normalization or threshold is chosen.

**Next step.** Retire this fixed classifier without providerTEST exposure. A
separately registered exact information-loss diagnostic on the saved TRAIN planes
can bound what any deterministic plane-only predictor, or a predictor also given
the writer label, could fit. Those would be oracle ceilings using supplied answers,
not new predictive accuracy or a repaired classifier. Keep all protected bodies
and closed source/view/model routes closed. No decipherment is established.

Original report/seal/results remain unchanged; no source or scientific rerun.
