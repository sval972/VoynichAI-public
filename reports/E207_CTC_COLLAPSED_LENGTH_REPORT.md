# E207 — Exact expected character-count training objective

2026-10-04. Generated numerical qualification; no historical practice or manuscript input.

## Result

All15 scientific fixtures,30 short distributions/2,178 exhaustively enumerated frame paths,60 finite-difference directions,three longer numerical cases andfour CTC integration cases qualify. The expected collapsed length and its gradient agree with independently enumerated categorical paths, not just another use of the same formula. Maximum short enumeration discrepancy is 2.22044604925e-15; maximum central-difference discrepancy is 2.49800180541e-10. Maximum float32-input/device-transfer discrepancy is 5.03235355609e-08, within the frozen2e-6 limit. Zero-weight integration preserves the existing CTC objective and every generated gradient exactly.

## What is being calculated

A CTC reader assigns a distribution over blank and letter labels to each image column. A complete path is collapsed by joining adjacent identical labels, then removing blanks. Its resulting length is N. The exact expectation is

E[N] = sum_t (1-p_t(blank)) - sum_(t>0,k nonblank) p_t(k)p_(t-1)(k).

Adjacent repeated letters contribute once; equal letters separated by blank contribute twice. The candidate adds one quarter of ((E[N]-target length)/max(target length,1)) squared to the existing normalized CTC loss. Empty targets use target0 and divisor1. There is no new alphabet, decoder, language model or favorable coefficient search.

The independent oracle sums every short path and uses the categorical score-function derivative for its gradient. Longer cases use separate explicit probability derivatives. Finite differences check two fixed directions in each short case. GPU checks use float32 GPU inputs transferred into the CPUdouble objective; they verify that transfer/backpropagation path, not a GPUdouble softmax implementation. CTC integration shares Torch's existing CTC primitive, while the added length gradient has an independent probability calculation.

## Limits and next gate

The penalty is the square of a deviation of the MEAN length. It is not the mean squared deviation and does not constrain the length distribution's variance. Correct mean length does not ensure correct letters, order, beam output length or a unique reading. A wrong-label control can also learn a plausible length. Extra-letter and blank-refusal results therefore must accompany any omission improvement.

No training images, native text, CAL, FINAL, unselected, author-test or language samples were read. Existing sources and all previous failed gates remain unchanged. Both guarded runs finish with zero new storage events. The subsequent experiment must separately register model integration/replay before a matched historical practice comparison. No Azure, reset, publication or contact.

## Plain-language explanation

**Question.** Can we give the image reader mathematically correct feedback when it predicts too few or too many characters?

**Approach.** We calculated the average number of characters implied by its column probabilities. On small examples, an independent method checked every possible prediction path and its training gradient.

**Findings.** Every registered numerical check passes, including empty targets and repeated letters. Setting the new feedback weight to zero recovers the existing training calculation exactly.

**Limits.** The right number of characters can still be the wrong reading. This work checks the mathematics, not actual reading accuracy or Voynich meaning.

**Next step.** Test the new objective through the complete model and matched practice controls, preserving wrong-label and blank results. Only then assess whether it helps unfamiliar writing under a frozen evaluation.

[Protocol](../experiments/E207_collapsed_length_protocol_v1.md), numerical cases, integration cases, [independent audit](../results/E207/v1/validation.json).
