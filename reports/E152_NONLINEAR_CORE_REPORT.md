# E152: Nonlinear and empty-input objective gradients pass

2026-10-02. [Protocol](../experiments/E152_nonlinear_core_protocol_v1.md), gradient cases, [summary](../results/E152/v1/summary.json), [verification](../results/E152/v1/validation.json).

## Mathematical result

The two-layer tanh emission core passes all432parameter derivative checks across16frozen tiny cases. Maximum central-difference error is about1.02e-10, below the registered2e-6tolerance. Four cases have empty targets. Their loss is normalized per input time step; real-target loss is normalized per target length. A separate exhaustive path-probability objective independently checks every derivative and source-free loss.

Twenty-four fixtures cover initialization, bias rows, nonlinear backpropagation, empty versus nonempty scaling, joint optimizer/global clipping, mutation protection and extreme finite activations. All9,588prior hashes pass. No source data or model fitting was used. The result certifies these numerical controls, not handwriting accuracy or a model choice for Voynich.

## Frozen next fit and exposure

The next source1-only control uses64hidden units and30output classes, identical initialization/order for paired and cyclically mispaired targets, and explicit zero-ink empty-target examples. All42eligible source1exports enter FIT, with the old19/23development split preserved as history rather than erased. The second manuscript's pixels remain unopened.

The proposed200balanced epochs, fixed greedy/beam32scores and software-blank lengths are engineering controls. Final weights and source2transport rules must be frozen before image acquisition. Source2text was previously exposed, so any later new-pixel result remains qualified prospective image transport. Historical glyph fidelity, rights and independent-reader gates stay open. [Next design](../experiments/E153_design_brief.md).

## Plain-language explanation

We checked the mathematics of a slightly richer model before training it. It has a nonlinear middle layer, which can distinguish more complex image patterns than the earlier linear model. We also checked an explicit rule that teaches empty input to produce an empty answer.

The numerical checks pass, but that does not tell us whether it will read the practice page well. Next we will fit it once using fixed settings and intentionally wrong labels as a control.

All fitting will use the already seen first page. The second picture stays unopened until the model and its test rules are fixed. This protects the next comparison from being tuned to the new picture.
