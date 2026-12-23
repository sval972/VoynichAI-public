# E1124 — A continuous separator process improves complete-line prediction

Registered30October2026; completed/audited across30–31October. Outcome
CONTINUOUS_JOINT_ADVANTAGE under the frozen rule. Adaptive TRAIN only.

## Plain-language explanation

**Question.** Did the stopped-word model succeed mainly because it was given the
glyph sequence, or does it remain competitive when models predict entire lines?

**Approach.** Compare that unchanged word model with one ordinary character
process that treats a space as an event. Both assign probabilities to complete
lines, including their glyphs, spaces and ending. Neither primary probability is
conditioned on the observed glyph string, length, first word or word count. Fit
only other physical-group folds, preserving both transcriptions separately.

**Finding.** The continuous process predicts complete lines better by about
.035/.039bits per glyph, with positive fixed resampling ranges in both witnesses.
Its conditional spacing loss and count error are also lower, meeting the joint
rule. Most of the improvement comes from predicting the glyph stream. The smaller
spacing increments have ranges crossing zero and are not independently firm gains.

**Why it matters.** The earlier word-model spacing win over a simpler gap model
does not establish a need for that word-reset construction. A generic continuous
separator process is a stronger full-line benchmark. This changes which explicit
model future production explanations must beat; it supplies no word meanings.

**Limitations.** These are reused, selected training lines and related witnesses.
The two laws differ in beginning/end handling and parameter tying as well as
continuity. Score differences do not isolate a historical cause. Neither law has
yet passed free-line recurrence or comprehensive manuscript-generation checks.
No language, physical alphabet or decipherment is established; no certified
intermediate-breakthrough standard is met, and novelty is unresolved.

**Next step.** Freeze a finite free-generation check of these two existing line
laws against actual word repetition, with generated lengths/counts and honest
censoring. Check prior template-based studies first; do not refit the winner,
choose seeds after outcomes, or open protected data for routine development.

## Frozen laws, inputs and accounting

[Protocol](../experiments/E1124_FULL_LINE_PROCESS_PROTOCOL.md),
[registration](../data/metadata/E1124_preregistration.json),
code freeze.
Only sealed E1122derived TRAIN records are reconstructed by inserting the original
cuts into unchanged EVA streams.2257lines, original five physical-group folds,
682ZL/1575IT lines and43/45groups. No raw transcription, images, VAL, FINAL or
providerTEST. Existing source/baseline audits are reused, not repeated body access.

RESET is the exact E1122proper stopped-word/geometric-line generator. Its original
full numerator, glyph partition and conditional mask scores are reused by hash.
CONTINUOUS fits one ordinary order2/backoff character/SPACE/EOS law, fixed old
smoothing. First SPACE is forbidden; after SPACE the fitted row is restricted to
glyphs; after a glyph the complete row includes EOS. Positive EOS chance within
at most two steps establishes proper stopping. All nonempty valid spaced lines
have positive probability. No dictionary or explicit q override is added.

Full-line probability is a joint prefix/EOS probability. Secondary spacing
forecasts explicitly condition on the supplied glyph stream and sum ALL binary
masks/counts. For both laws, full loss=glyph-stream loss+conditional-mask loss.
All components below use original glyph count, not the older internal-gap unit.
Average within physical group, then weight groups equally.2000paired fixed-score
group draws/view, seed1124, same draws for all three components. These ranges
omit refitting, adaptive selection and corpus-sampling uncertainty.

## Results

Positive gain favors CONTINUOUS, bits/original glyph. Brackets: fixed paired
2.5–97.5% resampling ranges.

| Witness | Full-line gain | Glyph-stream component | Conditional-mask component |
| --- | ---: | ---: | ---: |
| ZL | .034973[.023194,.046364] | .030599[.021227,.040076] | .004374[-.002909,.010510] |
| IT | .038968[.029219,.047399] | .035886[.026535,.044765] | .003081[-.001114,.006595] |

Primary points exceed.01 and lower ranges exceed0both. Secondary conditional-mask
point losses and expected-count MSE favor the SAME winner both, as required.
The joint rule did not require the secondary mask ranges positive. Do not report
them as significant individual improvements. Full gain is negative in5/43ZL
and5/45ITgroups; mask gain negative11/43and14/45. All retained.

| Witness | Equal-group full loss RESET→CONT | Count MSE RESET→CONT | Count bias RESET→CONT | Cut Brier RESET→CONT |
| --- | ---: | ---: | ---: | ---: |
| ZL | 2.508863→2.473891 | .957932→.885149 | -.216874→-.090294 | .025768→.024362 |
| IT | 2.543239→2.504271 | 1.154540→.983479 | -.311433→-.160685 | .028728→.027909 |

Count errors average per line within group; Brier per available gap within group.
Pooled full gains .050299/.057398 also favor CONT. Original denominators differ
across units; totals conserve within each definition, not by mixing units.

Both character priors observe the same number of fitting events: each interword
SPACE in CONT replaces one word EOS in RESET, plus one line EOS. But context
tying differs. CONT has26alphabet events including SPACE, one LINE role and
220–235ZL/263–279IT observed order2rows across folds. RESET has25glyph events,
one ALL word role and189–203/230–247rows, plus its separate q/count parameters.
CONT ties actual line beginnings; RESET repeatedly applies a word beginning and
the externally fitted q-event adjustment. Equal populations/smoothing do not
establish equal flexibility or attribute gains solely to continuity.

## Verification, resources and closure

Seven scientific checks pass before native fitting: exact independent counts and
row normalization/EOS bound, reversible valid-space rendering, exhaustive tiny
line/mask sums and marginals, primary prefix probabilities, physical-fold
isolation, symmetric decision/tradeoffs, group weighting and paired conservation.
Native independent audit rebuilds10training count sets/488552event updates, uses
direct prefix products and a context-dictionary sum distinct from production's
binary graph.2257line identities,99948cut posteriors, every new local factor,
full/glyph/mask scores, original baseline hashes and4000paired draws verified.
Maximum log difference0; marginal2.820e-14; gain2.842e-14bits. Program agreement
verifies this mathematics, not historical truth or a separate human reading.

Production receipt90.80s, independent audit19.90s;9.10MB before final documentation.
No failure/censor or target exclusion. Original code/output/source seals unchanged.
Latest actual core usage1%used/99%remaining, weekly window; secondarynull. No
reset redemption, reset wait, cloud, contact, publication or push.
Exact fixed comparison CLOSED; continue the research Goal with the next justified
question. No post-outcome context, smoothing, support or threshold rescue.
