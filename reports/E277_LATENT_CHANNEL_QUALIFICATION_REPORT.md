_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E277: learning choice preferences without observed expansion paths

2026-10-04. Scientific arithmetic and all four registered qualification predictions PASS. [Protocol](../experiments/E277_latent_channel_qualification_protocol.md); [validation](../results/E277/v1/validation.json). Source-free qualification, not historical or native recovery.

## What changed


The source-free dataset has32possible observations with exact expected counts totaling1000, from a fixed seven-word normalized prior and three marked actions. These are expected counts, not1000independent sampled observations. The hidden generation parameters create the test data but are not supplied to fitting. Both actions aa→x and ab→x can explain x; the model retains that ambiguity. It does not choose an arbitrary single path to train on.

## Outcomes

| Frozen check | Result |
|---|---|
| Dynamic probabilities and expected counts versus exhaustive paths | PASS:126word/parameter cases,1376output checks |
| All60penalized objective updates nondecreasing | PASS |
| Final penalized objective improves by≥0.001 | PASS: 3326.923233→3066.991904 negative-objective units |
| Some observations retain multiple positive originals | PASS: 1 of32 |

Unpenalized natural-log data loss changes from3326.923233 to3065.928934; ridge cost is reported separately in the retained trace. Final parameter change is4.44e-16. Continuous log weights are evaluated before any rational rounding. The fixed60updates are not a claim of global optimality or exact hidden-parameter recovery. Ridge changes the target, so no exact-parameter recovery gate was registered.

## Verification and limits


This validates a calculation under supplied possibilities. It does not learn glyph meanings, source language, topology, a historical mechanism or semantics. A high posterior under a chosen model is not calibrated confidence. Unsupported observations raise instead of being silently removed from fitting. Identifiability, alternative channels, finite-sample robustness and misspecification remain open.

## Plain-language explanation

**Question.** Can the program learn how often abbreviations are used without being told the expansion of every observed word?

**Approach.** I built a small test where every possible outcome and explanation can be counted. The program considers all explanations and updates its preferences from their probabilities.

**Findings.** Its calculations agree with independent complete counting, and fitting improves its explanation of the observations. Some words remain ambiguous, and the program preserves that uncertainty.

**Limitations.** This small test gives the program the possible abbreviation rules and the original-word probabilities. Voynich gives us neither. Correct software alone is not a decipherment.

**Next step.** Register a historical test that removes occurrence-level expansion labels from fitting while retaining and disclosing the known rule inventory and source prior. Compare recovery and observed-string prediction with a fixed uniform channel and the earlier supervised result.
