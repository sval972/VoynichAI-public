# E271 — Correcting abbreviation opportunities improves prediction, but RAW still wins

2026-10-04. Scientific audit v2 **PASS**. Two registered predictions pass and one fails; joint descriptive result **FAIL**. The position channel improves original surface density over the old heuristic under both fixed source priors and retains 95/100 exact mixture expansions. Its mixture still loses to the matched direct RAW model. No Voynich unit, key, language, sound or translation is established.

## Question and estimator

E267 counted literal characters globally, including positions where a longer competing abbreviation could not be used. It compared those counts with occurrences of actions available only at some positions. Those weights define a normalized channel, but need not estimate actual conditional choice rates. E271 learns each marked action's weight from the alternatives available at the annotated canonical offset. Literal-only positions provide no information about unavailable alternatives.

Keep the exact five training folds, FULL marked inventories, source annotations and both E269 canonical source priors. Fit a conditional log-linear model with literal reference weight1 and fixed ridge1. Fit POOL/START/INNER separately, share the three fits across two declared channels, and retain an equal mixture of separately normalized pooled and role-specific choices for POSITION. No target answer, length, word identity, neighbor, EOS feature, new action or source repair enters fitting. Annotations provide the true action path: this is supervised estimation, not hidden-key learning.

Freeze numerical weights at micro-resolution as exact positive Fractions. This numerical optimum is approximate; the objective is strictly convex, but we do not claim an exact floating-point global certificate. Independent gradients, Hessians, traces and rounding pass their frozen checks. All historical residuals are below1.5e-6 and the independently checked Hessian eigenvalues are at least1 within numerical tolerance.

## Unchanged pilot and complete surface probabilities

Reuse every complete canonical candidate set and source-prior Fraction from E269. Positive weights and unchanged actions preserve inverse support. Sum every canonical text once with its full conditional writing probability; source EOS generates length. No best-path score or supplied target length substitutes for complete-observation evidence. Compare with E270's exact RAW probabilities. All100 originals are supported in all four configurations; equal-page means retain72 page-event identifiers.

Lower bits mean better prediction. The final column counts incorrect originals with declared word posterior at least99%; those probabilities remain uncalibrated.

| Channel / canonical source | New mean bits | New equal-page mean | Old heuristic mean bits | RAW mean bits | Exact expansion | Wrong ≥99% |
|---|---:|---:|---:|---:|---:|---:|
| OPPORTUNITY_POOL / OPEN_M2 | 15.237300 | 15.490556 | 16.394700 | 13.109074 | 94/100 | 1 |
| OPPORTUNITY_POOL / LEX90_M2_10 | 13.615067 | 13.900300 | 14.762602 | 12.188099 | 95/100 | 2 |
| OPPORTUNITY_POSITION / OPEN_M2 | 15.008578 | 15.270216 | 16.394700 | 13.109074 | 94/100 | 1 |
| OPPORTUNITY_POSITION / LEX90_M2_10 | 13.384900 | 13.678992 | 14.762602 | 12.188099 | 95/100 | 1 |

POSITION improves by1.386122 bits under OPEN_M2 and1.377701 under the mixture. Both token and equal-page comparisons pass. The mixture still loses to RAW by1.196802 bits per word, so that registered prediction fails. Both channels retain94 OPEN /95 mixture correct expansions. No model is selected because another gate failed.

All67 actually altered permutations remain supported. Each configuration assigns at least99% word posterior to10 of them, down from13 under the old heuristic. These strings can accidentally form words: this is not a semantic false-acceptance rate or calibration. The33 unchanged permutations and100 zero-probability sentinels are preserved. One original true word remains outside positive candidates; zero support is not repaired or hidden.

## Source-free discriminator and verification failure retained

Nine marked x→aa examples and one literal aa example have an eligible rate9/10. Adding1,000 unrelated literal ab words leaves the opportunity weights unchanged. Fixed ridge yields new abbreviation probability692223/892223, closer to9/10 than the old global-count probability19/2024. This is a deliberately regularized estimate, not exact recovery of the generating rate.

All79 fixtures pass. Independently enumerated toy surfaces account for mass1 in126 canonical/channel cases, with22,754 exact output/path checks. The historical audit reconstructs all opportunity sets and selected counts, verifies15 fits, checks81,412 canonical candidate probabilities, and reproduces all1,200 inverse records and1,200 density comparisons, truths, modes, length posteriors, references, group metrics and predictions. Prior seals pass.

The first audit failed a source-free rounding assertion: it incorrectly required the micro-rounded weight at an exact bisection optimum to equal the rounded weight of the allowed approximate Newton endpoint. They differ by two micro-units. The endpoint's gradient is within the original tolerance. The original verifier and failed logs remain unchanged; a separately frozen v2 independently replays the one-dimensional update and checks distance to the optimum. No primary fit, threshold, prediction or result was changed. The earlier pre-registration fixture's mistaken17-action constant was also retained and corrected to12 before historical access.

Primary 70.25s / audit v2 125.71s; original failed audit 4.55s. No physical storage events, new corpus, GPU, Azure, native/protected access, reset, contact or publication.

## Decision and next research

Retain the opportunity estimator as a verified historical control, with the RAW-density failure and adaptive pilot limitations. The source inventory, annotated training paths, known Old Norse source identity and repeated words provide strong external information unavailable for Voynich. Improved prediction is not semantic evidence. Do not expand an arbitrary feature/ridge/source-mixture grid around this result.

The old100 cases were selected from changed words, not all historical writing. A separately frozen all-word held-page sample can test scope and expose resource limits without selecting easy cases or favorable source mixtures. Independent period lexical passages and physical glyph/spacing evidence remain necessary; LR020 is pursuing the actual glossary route without adding a crib. Native protected evaluations remain closed.

## Plain-language explanation

**Question.** Were we estimating abbreviation habits fairly?

**Approach.** We counted the writer's choices only where each abbreviation could actually be used. We then tested the revised model on the same old examples and checked its calculations independently.

**Findings.** Prediction improved substantially and95 of100 expanded answers stayed correct. A simpler model of written characters still predicted the actual spellings better. Knowing how to expand familiar abbreviations is not the same as explaining an unknown manuscript.

**Limitations.** This test uses a known historical text with annotated training examples. Its answer confidence is not calibrated, and it does not translate Voynich. A numerical audit mistake was corrected openly; the failed version is preserved.

**Next step.** Test a broader, fixed sample and seek historical word and physical-sign evidence that can support or contradict a real reading.
