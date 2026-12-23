# E052 - Repetition under the frozen short-context character model

## Plain-language explanation

The previous reference arrangements produced more repeated symbols inside words than the manuscript contains. That could sound like an unusual language clue. We checked a stronger explanation: the character model already trained in E046, which remembers only the previous two characters and knows when words tend to end.

Without retraining, that model predicts much closer repetition levels. Under equal-page-group averaging, it now predicts slightly less repetition than the manuscript, so the direction of the earlier difference reverses. When all words are pooled, its average is especially close. This suggests ordinary local spelling constraints can account for much of what looked unusual against shuffled symbols.

The model is not a translation, and it does not perfectly match the data. Some page groups go in opposite directions, one development fold differs from the others, and matching an average does not match every repeated-letter pattern. Next we need known-language controls to learn whether an anagram-based language test could distinguish the right answer from convincing wrong answers.

## Frozen computation

[Protocol](../experiments/E052_markov_moments_protocol_v1.md), [registration](../data/metadata/E052_preregistration.json). Restored all ten E046 Q count snapshots unchanged. No training, smoothing adjustment, context search, lexical fit or terminal-tail model. Each evaluation group uses the already saved model excluding its development fold. Existing adaptive development exposure remains disclosed.

The diagnostic conditions Q on each original EVA word's supplied length, including the EOS probability at that length. It computes the exact finite sum defining expected equal-character pairs, using float64 dynamic programming. This is a structural moment diagnostic, not a new unconditional probability score. Canonical STA expectations were not computed: EVA character moments cannot silently stand in for canonical segmentation.

## Primary result and marginal-reference comparison

Equal physical-group mean of equal-unit pairs per token:

| Witness | Observed | E051 POOL | E051 COLUMN | Frozen Q given length | Observed minus Q |
|---|---:|---:|---:|---:|---:|
| ZL EVA | 0.548029 | 0.991720 | 0.663218 | 0.508241 | +0.039787 |
| IT EVA | 0.550620 | 0.986675 | 0.657755 | 0.502720 | +0.047900 |

The negative E051 residual becomes positive. Its absolute size is smaller than the COLUMN residual, but no prespecified equivalence tolerance was registered, so this is not a claim of statistical equivalence or complete explanation. POOL/COLUMN condition on observed folio-specific marginals; Q uses excluded-fold fitted transitions and supplied lengths. These references are not nested conditioning levels and the comparison is descriptive.

| Witness | Pooled observed per word | Pooled Q expectation | Pooled residual | Positive / negative folio residuals |
|---|---:|---:|---:|---:|
| ZL | 0.552860 | 0.556211 | -0.003351 | 23 / 20 |
| IT | 0.544195 | 0.539655 | +0.004540 | 24 / 19 |

The equal-folio primary endpoint remains primary. ZL's pooled residual changes sign; lightly and heavily represented physical groups make different contributions. Near agreement of the pooled means is neither a selected success criterion nor proof that the full multiplicity distribution matches.

Five equal-folio development-fold residuals (folds0-4): ZL[+0.066572,+0.014374,+0.026204,-0.010185,+0.081520]; IT[+0.071584,+0.017858,+0.043209,-0.001888,+0.089516]. Every single-group deletion retains a positive overall primary residual: ZL[0.034455,0.045572], IT[0.041424,0.053989]. These are descriptive diagnostics, not confidence intervals or independent held-out confirmations.

## Numerical evidence and checks

For each length, the dynamic program tracks prefix mass, weighted counts of each character, and weighted collision counts. Emitting c adds the previous count of c to the collision total. Multiplication by the final EOS row produces both the length normalizer and its collision moment. Conditioning on survival alone would be incorrect; a dedicated asymmetric-EOS test detects that error.

The independent verifier uses separate per-character factorial count moments, flat-state transition accumulation and reconstructed probability rows. It checks113 source/fold/length moment records, all11,349 original evaluated-word probability vectors and264,075 numerical comparisons.22 scientific tests pass, including exhaustive tiny-alphabet word/EOS enumeration, a uniform closed-form model, one/two-character boundaries and mass conservation. All1,622 prior hashes remain intact. [Validation](../results/E052/v1/validation.json), factorial checks, complete outcomes.

Lengths1-13 were sufficient across all ten folds; each fold's maximum was defined by its existing evaluation words. The run took1.54seconds and saved about5.66MB, with a checkpoint after every fold. No GPU, Azure, new corpus or main-holdout use. No process remains active.

## Interpretation and next step

**Observation:** the frozen local character model produces much closer collision means than the marginal shuffles, with residual direction and averaging sensitivity retained. **Inference:** a deficit against independent-column arrangements does not by itself demonstrate information beyond local spelling constraints. **Unresolved:** full multiplicity partitions, language discriminability, historical encoding, canonical-unit behavior under Q, and semantics.

Do not fit further repetition features merely to improve this one mean. Close this native diagnostic sequence. [E053 design](../experiments/E053_design_brief.md) prepares known-language controls for a separately calibrated anagram-language test. Text-only language controls have different requirements from E038's manuscript-final-form controls; any replacement source must be explicitly labeled and must not be presented as the original Hauer-Kondrak corpus.
