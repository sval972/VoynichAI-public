# E208 — Complete-model character-count integration and precision replay

2026-10-04. Generated model controls; no practice images or manuscript input.

## Qualified result and preserved failure

Version2 qualifies all26 fixtures,16 fresh complete-parameter gradient points,320 experimental training updates/five full states,160 old-objective reproduction updates and16 final logit matrices. Maximum independent NumPyCTC/count loss discrepancy is 7.1054273576e-15; complete parameter-gradient discrepancy 9.53674316406e-07; global norm discrepancy 5.84900471168e-07. All original1e-12 loss/2e-6 gradient/norm limits hold.

The original exact replay gate FAILED at the first length-arm update. The loss was identical, but gradient norms differed by 8.48849097679e-08. Production separately transfers the CTC and count branches from GPUfloat32 logits to CPUdouble. Each branch's gradient returns to float32 before addition at the common GPU logits. The original replay shared one CPUdouble transfer and added branch gradients in double before casting. The mathematical objective is the same; the finite-precision computational graph differs. A deterministic added fixture demonstrates equal losses with different float32 gradients under these two graphs.

The registered v2 amendment changes only the separately named replay's precision graph to match production. It changes no model, input, coefficient, label, optimizer, threshold, budget or saved outcome. It replays every update and full state exactly. Original source/protocol/preregistration/verifier/failure/log remain intact; the original gate is not retroactively PASS.

## Scope and independence

All eight inputs are explicitly generated constants/noise/bars/ramps, with empty or opaque three-label targets. Fresh gradients use an independent NumPyCTC gradient plus explicit count derivatives, propagated through a separately seeded functional CNN. Full trajectory replay shares Torch primitives, Adam and the qualified count arithmetic/precision graph; it is separately orchestrated, not a second independent autodiff library. The zero-weight model exactly reproduces the old update at all160 steps/five states. No reading-accuracy prediction was made for the generated controls.

The mean-count penalty can still produce wrong letters or extra symbols and may trade off against CTC or blank refusal. Integration readiness does not demonstrate practice or unfamiliar-source benefit. No FIT, native, CAL, FINAL, language corpus, unselected or author-test data was read. All four storage guards have zero new events, including the two preserved failed verifier attempts. No Azure, reset, publication or contact.

## Plain-language explanation

**Question.** Does the new missing-character feedback work correctly through the whole image model?

**Approach.** We used artificial images with known targets, checked the complete model gradients independently, and replayed training step by step. We also verified that removing the new feedback exactly reproduces the old training.

**Findings.** The independent mathematical checks pass. The first replay exposed a tiny rounding difference caused by where two gradient branches change precision. After explicitly reproducing that graph in a separate replay version, every training step and saved state matches exactly.

**Limits.** These tests establish reproducibility and integration, not improved handwriting recognition or decipherment. The failed first replay is retained, and no tolerance was relaxed.

**Next step.** Register a matched historical practice comparison: unchanged data/model/budget, correct and wrong-label arms, zero versus fixed count feedback, and complete blank-refusal results.

[Original protocol](../experiments/E208_length_model_integration_protocol_v1.md), [precision amendment](../experiments/E208_precision_graph_amendment_v2.md), original failure, qualified v2 audit.
