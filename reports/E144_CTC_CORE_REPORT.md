# E144: Sequence-loss and gradient known answers pass

2026-10-02. [Protocol](../experiments/E144_ctc_core_protocol_v1.md), exhaustive cases, numerical gradients, [summary](../results/E144/v1/summary.json), [verification](../results/E144/v1/validation.json).

## Result and scope

The NumPy CTC core passes the frozen numerical correctness endpoint. Forty-two tiny feasible alignment cases agree with independent exhaustive path probabilities; maximum loss error is 4.44e-16 and gradient error 8.88e-16. Thirty central-difference cases cover 360 logit derivatives, maximum error 8.01e-11. Eight extreme-logit cases remain finite and agree with log-domain enumeration (maximum loss error 4.55e-13, gradient error 1.88e-13).

CTC sums permitted time-to-label alignments. Neighboring repeated target labels require an intervening blank; greedy decoding collapses adjacent identical path labels before removing blanks. Infeasible targets are rejected. Empty targets, nondefault blank index, shift invariance and edit-distance insertions/deletions are explicitly tested. This establishes a small computational core, not recognizer accuracy or a unique image-to-glyph alignment.

Twenty-four fixtures and independent probability-product verification pass. All 9,308 prior hashes pass. No source image/text was processed, model fitted, dependency installed or GPU/Azure used. These are deterministic engineering controls, not independent handwriting samples.

## Next action

Freeze a bounded linear-emission, whole-line CTC experiment on the E143 qualified source export. Compare correct image-text pairing with a fixed cyclic mispairing under equal updates and blank-image evaluation. No hyperparameter search or native data; preserve one-page exposure and annotation limits. [Next design](../experiments/E145_design_brief.md).

## Plain-language explanation

Before teaching software to read lines, we checked the mathematics that lets it learn from a whole line without being told where every letter is. For tiny examples, we listed every possible alignment and compared the answers with our faster calculation.

The answers and gradients match to small numerical errors. That means the learning calculation behaves as intended on these controls. It does not mean the model can read the practice manuscript, and it says nothing about Voynich meanings.

Next we will fit a small model once, with fixed settings, and compare it with intentionally mismatched answers and blank pictures. Those controls will help distinguish learning from the image from merely preferring common output characters.
