# E1364 — Does the recorded reason for a run break predict shortening?

Cycle 58 block 4. Freeze before numeric archive passes.

## Decision

Compare the amount of final-line shortening at documented paragraph-marker breaks with shortening at ends lacking an eligible consecutive successor. This addresses whether endpoint structure identified by E1363 concentrates at marked breaks or also occurs at endpoints created by sampling and layout. E037 examined terminal word variants and flagged sparse ZL marks. E1146's physical geometry gate and E1363's endpoint attribution remain closed. Park fresh image acquisition and another endpoint shuffle.

## Definitions and predictions

Take the last pair of each E1361 verified run with two or more lines. The final line must appear in the E1108 conservative edge ledger. MARKED requires reason paragraph_boundary with a verified numeric successor in that ledger. The mark is either the current line's end annotation or the following line's start annotation. It is evidence about the break, without resolving which annotation or whether it independently measures visual layout. GAP requires no_eligible_consecutive_next and null successor. This includes ineligible, unobserved, or page-terminal successors and may include actual paragraph ends. CONTINUATION requires an eligible successor outside the E1361 run population. Preserve this and unmatched endpoints separately as coverage categories. Exclude singletons from the contrast and retain their identities.

Shortening is preceding glyph count minus final glyph count. A paragraph-marker-specific terminal shortening mechanism predicts a larger value for MARKED than GAP. A mechanism in which the two observed endpoint types have similar terminal lengths relative to their immediate predecessors predicts a small difference. A positive gap can arise from how annotations were assigned or which lines survive eligibility. It does not identify a physical or linguistic mechanism.

Compare the mean MARKED minus mean GAP shortening within each group containing both, then average groups equally. Freeze before computing differences. Require at least 15 MARKED and 15 GAP endpoints in at least 8 common groups per witness, counting only endpoints in common groups. If either witness fails, emit support and category ledgers without calculating effects. Use 2,000 physical-group bootstrap draws, seeds 1364000/1. Label MARKED_SHORTENING if both means exceed two glyphs and both lower limits exceed zero. Mirror for GAP_SHORTENING. SMALL_TYPE_DIFFERENCE requires both intervals inside [−2,2]. Otherwise UNRESOLVED. Report the individual type means on the same groups if support passes.

## Exposure and verification

Read only the corresponding E1361 phase result and the two exact E1108 EVA boundary eligibility ledgers. The latter contain reasons and locators. E1108 and E1134 documented their prior source exposure and selection. This new test does not rerun them or open raw sources, transcription text, protected roles, images or external sources. Bind sealed hashes and match group, page prefix and one-step numeric successor. Verify every admitted run edge against E1108. Audit uses independent predecessor mapping and group resampling. Cover all endpoint classes and support failure in source-free fixtures. Cap each phase at 60 seconds and 4 MiB per decoded input/output. Preserve partials and retire unused slots on failure.
