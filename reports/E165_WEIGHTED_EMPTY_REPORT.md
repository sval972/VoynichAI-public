_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E165: Matched stronger-empty objective continuation

## Question and scope

Can one fixed stronger empty-target loss reduce invented text without sacrificing too much reading accuracy? This is an adaptive matched training comparison on the same 92 FIT lines from four documentary groups as E161/E162. Known Hebrew/Aramaic editorial targets are positive-control material; they are not evidence that Voynich is Hebrew. [Protocol](../experiments/E165_weighted_empty_protocol_v1.md), [preregistration](../data/metadata/E165_preregistration.json) and exposure were frozen before model updates.

The original E162 paired_varied/mispaired_varied models and complete Adam states were cloned into empty coefficients 1 and 4. All four arms share the same source sampling, generated-empty recipes and fixed extra 200 rounds. Real objective normalization, model architecture, input features, optimizer, clipping, decoder and references remain fixed. Multiplying the empty loss before optimizer clipping/Adam is the experimental recipe; it does not make parameter updates exactly four times larger. No coefficient grid, confidence threshold or intermediate checkpoint was selected.

## Practice reading

All 800 cumulative rounds, 51,200 new updates across the four arms and 1376 planned outputs completed. The endpoint was frozen before inference. Each FITsource has 6,400 cumulative real draws; group sizes remain 47/8/29/8, with 1,816 total reference characters. Practice references and model endpoints are adaptive controls, not unseen-source evidence.

| Model arm | FIT01 CER | FIT02 CER | FIT03 CER | FIT04 CER | Equal-source CER | Exact FIT lines |
|---|---|---|---|---|---|---|
| paired_1 | 31.3752% | 19.1111% | 39.2190% | 9.4862% | 24.7979% | 0 |
| mispaired_1 | 80.3738% | 77.7778% | 88.1154% | 75.8893% | 80.5391% | 0 |
| paired_4 | 30.3071% | 17.7778% | 38.7097% | 9.0909% | 23.9714% | 0 |
| mispaired_4 | 80.6409% | 78.2222% | 88.4550% | 75.8893% | 80.8019% | 0 |

Equal-source averages give each documentary source equal weight. Descriptive pooled-reference CER is 29.3502% for paired_1 and 28.5242% for paired_4; this different weighting is not the registered reading-cost endpoint. Character errors are insertions,deletions and substitutions relative to the declared whole-line editorial reference; they are not one-minus-a probability of correct reading.

## Generated-background refusal

The original 64-case grid is reused and exposed. The 16 new Gaussian construction cases use a frozen new seed formula and the same four lengths/four amplitudes. Four A0 whites duplicate existing white, leaving twelve newly seeded nonwhite rasters. Generated backgrounds are not a representative natural-paper sample. Every construction is retained and role metrics remain separate.

| Model arm | Decoder | Reused nonempty /64 | Reused labels | New-noise nonempty /16 | New-noise labels | Total nonempty /80 |
|---|---|---|---|---|---|---|
| paired_1 | greedy | 0 | 0 | 2 | 2 | 2 |
| paired_1 | beam32 | 0 | 0 | 2 | 2 | 2 |
| mispaired_1 | greedy | 2 | 2 | 0 | 0 | 2 |
| mispaired_1 | beam32 | 2 | 2 | 0 | 0 | 2 |
| paired_4 | greedy | 0 | 0 | 1 | 1 | 1 |
| paired_4 | beam32 | 0 | 0 | 1 | 1 | 1 |
| mispaired_4 | greedy | 2 | 2 | 0 | 0 | 2 |
| mispaired_4 | beam32 | 2 | 2 | 0 | 0 | 2 |

Exploratory retained-case observation: both correctly paired models are empty on all 64 reused background cases in both decoders. All their false outputs occur on newly seeded noise. On prospective T320/A64 noise, both select codepoint 1500 (U+05DC); exact transcript probability is 68.16% for ordinary weight and 73.18% for stronger empty weight. Stronger training reduces the number of false cases while increasing the model probability of this remaining false answer. These are model probabilities, not probabilities of correct reading.

Paired_4 nonempty background outputs:

- greedy, prospective_Gaussian_background, prospective_Gaussian:320:64: codepoints [1500].
- beam32, prospective_Gaussian_background, prospective_Gaussian:320:64: codepoints [1500].


## Registered predictions

- Practice readiness: **PASS**, every paired_4 beam source CER <=50% and strictly below its corresponding mispaired_4 source.
- Strict refusal: **FAIL**, both paired_4 decoders empty on all 80 background constructions.
- Reading-cost limit: **PASS**, paired_4 equal-source beam CER <=paired_1 plus 5 percentage points. Observed signed difference is -0.8265 percentage points.
- Joint engineering readiness: **FAIL**, all fixed work and all three preceding components.
- Secondary false-output improvement: **PASS**, paired_4 beam total nonempty count strictly below paired_1.

A joint failure remains a failure even if individual components improve. A pass would establish only these finite practice/generated-control endpoints, without certified physical glyph truth, natural-negative robustness or manuscript transport. The single seed and shared training samples do not support a population confidence interval or universal causal effect.

## Verification and preservation

79 fixtures pass, including coefficient derivatives and exact restoration/writer controls. The independent verifier reconstructed 200 resumed sampling rounds,6,400 training background rasters, all 51200 new updates and 11 checkpoints. It checked all 1376 outputs, 48 metric rows, 2752 independent graph probabilities and 22016 beam bounds, plus 12 new nonwhite raster identities and 10530 prior sealed paths. Maximum independently reduced feature difference is 1.11e-16. [Validation](../results/E165/v1/validation.json), all outputs, metrics, [summary](../results/E165/v1/summary.json) and endpoint freeze preserve the result.

E160's volume failure and all earlier failed reading/refusal endpoints remain unchanged. The E162 IO failure and verified resumption are retained. New checkpoints use the previously tested buffered verified writer. No new manuscript source was acquired; CAL/FINAL/unselected/author-test/native final closures remain intact. No GPU or Azure resource was used.

## Next step

The [E166 proposal](../experiments/E166_design_brief.md) freezes all four models and the complete evaluation contract before opening the two documentary CAL sources. All model arms are evaluated without selecting a practice winner; source identity/editorial policy/geometry and incidental literature exposure remain qualified. No CAL text may enter feature design or fitting before that documented frozen evaluation, and no same-CAL tuning follows a failure.

## Plain-language explanation

We asked whether teaching the reader more strongly to stay silent on empty examples would reduce invented characters. We copied the same trained readers and continued them with identical practice material; one copy gave empty examples their usual weight, and the other gave them four times the weight. We also included some newly generated noise images that were not used to choose the setting.

The stronger-empty reader averages about 24.0 character corrections per 100 reference characters across the four practice manuscripts, giving each manuscript equal weight, compared with 24.8 for the usual-weight copy. Its strict no-false-text check failed, and its complete registered readiness check failed. Both readers stay silent on the old background grid, but the new noise images still expose false answers. The stronger reader assigns about 73% model probability to one invented answer; that number is not a 73% chance that it read real writing. The tables retain every failure and the separate practice-versus-empty results.

These are practice pages and artificial backgrounds, so they cannot tell us how well it reads a different historical manuscript or whether Voynich marks mean these letters. No decipherment or language identification follows. Next we will lock the readers and evaluate the reserved calibration manuscripts under a separate frozen plan, keeping the final-test manuscripts closed.
