# E404 — Loss-precision contribution isolated; mixed chain qualifies

## Outcome

**C1 SUPPORTED, C2/C3/C4 PASS.** At identical saved synthetic logits, CPUfloat32 CTC has an empty-target gradient error absent at CPUfloat64 precision. The separately registered existing CPU64-loss policy passes all six full CPU32/GPU32 chain comparisons, keeping the same cases, denominator and1e-4 tolerance. **E403 remains failed and unchanged.** No real handwriting pixels, protected research values or native data entered GPU.

## Same-input diagnosis

Both CPU precisions receive identical, exactly float32-representable numbers from the saved GPU32 logits. The three ordinary/repeated/empty cases and all derivative arrays are retained. The empty target additionally has a direct analytical reference: its loss is the negative sum of blank log probabilities, with logit derivative softmax minus the blank indicator.

For that case, CPU32 loss differs by **4.27474e-6**, and its maximum logit-gradient error is **9.24540e-6**. CPU64 loss matches the reference, and gradient error is **7.43849e-15**. The analytical and independent sequence references agree within2.132e-14. This demonstrates a CPU loss-arithmetic contribution without needing a GPU forward discrepancy; it does not attribute every network error or certify arbitrary GPU calculations.

## Separate mixed policy

All nine full chains transfer logits to CPUfloat64 for CTC and differentiate through the copy back to the network's device/precision. Three CPU64 baselines reproduce the old E403 baselines within1e-12. Six CPU32/GPU32-to-CPU64 comparisons pass the unchanged1e-4 absolute bound; their largest full-chain difference is **8.01834e-7**, including the empty control. Independent loss/logit-gradient recalculation differs by at most **2.97657e-8**. Three source-free shape/analytical fixtures pass. No old result was rerun or regraded under this policy.

The two source-free timing updates used width1004 and52 classes, with CPU64 loss. They took **0.1435 and0.0523 seconds**, the first including warm-up effects. Torch's measured allocation maximum was **109,314,560 bytes** and reservation maximum **117,440,512 bytes** during that short probe. These are allocator measurements, not whole-device or future-run peak guarantees. No real source pixels were used; only previously permitted TRAIN widths/class count set the synthetic dimensions.

Producer and independent storage guards completed in **9.01 and3.05 seconds**, with no physical storage event. Existing Python3.12.14, NumPy2.3.5, Torch2.6.0+cu124 and GTX1070 were used; no GPU CTC, package/runtime replacement, source acquisition, image view or Azure resource.

## Limits and next work

This qualifies finite numerical controls and a short operational probe. It is not learning, recognition, intrinsic glyph discovery or Voynich decipherment. E402 still decodes blank, E403's CPU32-loss route remains failed, and protected evaluation answers remain uninspected research values.

Register a longer paired/mispaired known-script training run with exact update/endpoints, matched target frequencies and feasibility, blank-image controls, checkpoints and a bounded stop plan. Give advance duration/storage/machine-on notice. Preserve every nominal TRAIN case under the finer geometry; no word/view/target changes. Protected evaluation remains conditional on a frozen model/event. Native cipher/mechanism research should continue alongside this visual qualification track, with independently registered assumptions and false-fit controls.

## Plain-language explanation

**Question.** Was the failed numerical check caused partly by how the loss was calculated?

**Approach.** I fed exactly the same numbers to two CPU precision settings and checked an especially simple empty-answer case, then tested the full model chain under a separately registered policy.

**Findings.** More precise loss arithmetic removes the observed contribution, and the complete controls now pass without loosening their threshold.

**Limitations.** This makes a training calculation more trustworthy; it does not make the model read handwriting or translate Voynich.

**Next step.** Run a longer controlled known-script training comparison while continuing native mechanism tests. Keep all previous failures and protected evaluation rules intact.
