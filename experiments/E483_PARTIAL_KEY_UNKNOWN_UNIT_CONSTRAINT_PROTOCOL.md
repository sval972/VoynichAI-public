# E483 — Can unknown-unit words reject fixed partial key values?

Separately frozen after E482. Same all718SanskritBASE_MARKreference TRAIN words, same two correct-anchor/one false-anchor candidate partial keys. No fresh evaluation, native data, unit grammar prior, new source segmentation or model training.

For every word/candidate, fix all33observed-unit values exactly, including unused fixed values that constrain injectivity. Unknown units may receive any nonempty literal substring length1–16, with repeats sharing values within that word and no collision with fixed/other local values. Each word has its own unknown completion; no global key is inferred or assumed. This is a necessary local constraint, not a complete decipherment.

Search source unit order and ascending substring length with an independent copy of the immutable E475model family. Cap5,000nodes per word and stop at the first valid witness. FEASIBLE_LOCAL_WITNESS proves existence only, INFEASIBLE_COMPLETE_LOCAL proves no completion under these fixed assumptions, UNKNOWN_CENSORED proves neither. Never infer uniqueness from a single witness or count censored zero as refusal.

Retain all718words, three candidates, original12cribs/fouradditional anchors and source roles. Main question is previously abstained NON_ANCHORwords. P1 eight correctness fixtures pass. P2 actual partial key is never complete-infeasible; verify its provided true full-source expansion remains a valid bounded witness. P3 predicted the false key is complete-infeasible for at least one previously abstained non-anchor word. Preserve failure/censoring without changing cap or key values.

Freeze every local result/witness/count before independent recursive search with same order/bounds and direct witness/injectivity checks. Shared family/source disclosed; finite solver replication is not independent linguistic evidence. Short guarded CPU expected<1minute/<10MB, max300seconds perworker, checkpoints permodel. No images/protected text/network/GPU/Azure/model updates. Next assess whether evidence lies in unseen-unit coverage, within-source aliases or unit-form assumptions; no raw-context reader rescue.
