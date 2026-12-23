_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E163: Frozen posterior and controlled-length diagnosis

## Question and scope

Does summing alternative CTC paths favor a nonempty transcript on letter-free input, including when the single most likely label at every position is blank? This is an adaptive diagnosis of the fixed E162 round600 models and generated E156 controls. There is no retraining, changed decoder, threshold, acquisition or new manuscript evaluation.

The [protocol](../experiments/E163_posterior_length_protocol_v1.md) and [preregistration](../data/metadata/E163_preregistration.json) were frozen before scoring. A registration Path-versus-string writer error was preserved in attempt001; registration succeeded after that orchestration fix. The first attempted scorer refused the absent registration and never scored a model. Scientific recipes and predictions did not change.

## Construction and outcome

All 1024 planned outputs completed:64 original grid constructions plus64 software repetitions, four arms and two decoders. The64 original constructions contain52distinct rasters; four lengths of white input each appear four times. Repetition reuses each fixedT40 emission block 1/2/4/8 times. Those are software score matrices, not newly observed or physically reconstructed manuscript scans.

| Construction | Model arm | Cases | Greedy nonempty | Greedy labels | Beam nonempty | Beam labels | Beam nonempty, every frame blank |
|---|---|---|---|---|---|---|---|
| original_grid | paired_white | 64 | 32 | 152 | 32 | 177 | 0 |
| original_grid | mispaired_white | 64 | 32 | 115 | 32 | 320 | 0 |
| original_grid | paired_varied | 64 | 2 | 2 | 3 | 3 | 1 |
| original_grid | mispaired_varied | 64 | 0 | 0 | 0 | 0 | 0 |
| score_repetition | paired_white | 64 | 32 | 255 | 32 | 254 | 0 |
| score_repetition | mispaired_white | 64 | 32 | 345 | 33 | 474 | 1 |
| score_repetition | paired_varied | 64 | 4 | 15 | 6 | 11 | 2 |
| score_repetition | mispaired_varied | 64 | 0 | 0 | 1 | 1 | 1 |

Exact selected and empty transcript probabilities are evaluated independently of the pruned beam's accumulated mass. Prediction1 is **PASS**: all nonempty paired_varied original-grid beam outputs must favor their selected transcript over empty, nonvacuously. Prediction2 is **PASS**: some paired_varied repetition greater than1 must produce a nonempty beam transcript while greedy remains empty.

| Original case | Output label IDs | Nonblank best frames | Every frame blank | Selected minus empty log probability |
|---|---|---|---|---|
| background:40:horizontal_ramp:64 | 28 | 1 | False | 0.119226694 |
| background:160:Gaussian_noise:64 | 18 | 1 | False | 0.649148663 |
| background:320:Gaussian_noise:64 | 18 | 0 | True | 0.092458519 |

Controlled paired_varied beam-only repetitions:

- background:40:Gaussian_noise:64, repeat 4, T160: labels [28], log margin 0.235766350.
- background:40:Gaussian_noise:64, repeat 8, T320: labels [28, 28], log margin 1.031197500.

These are model likelihood comparisons. A positive log margin says that the selected transcript beats empty under this model; it does not certify writing, glyph identity, source fidelity or language. All-frame blank preferences concern a particular best path. CTC transcript probability adds paths that collapse to the same transcript, so the two questions differ. Score repetition changes the number of alignment opportunities while preserving each repeated position's scores; no claim about physically lengthening a background follows.

## Verification and limitations

54 scientific fixtures pass. The independent verifier reconstructed all 256 score blocks from the frozen weights and separate raster/scalar-feature code; maximum scalar emission difference2.84e-14. All1024 outputs, all 512 prior background outputs, 512 repeated-output invariants, 2048 graph probabilities, 16384 pruned-prefix bounds and 16 metric rows were checked. 10458 prior sealed paths were verified. [Validation](../results/E163/v1/validation.json), full outputs, [metrics](../results/E163/v1/metrics.json) and [summary](../results/E163/v1/summary.json) preserve every result.

This is a single fixed model endpoint on reused synthetic controls. It is not independent natural-background testing, a population failure rate, or calibration. Best-path silence does not prove absence of a weak writing signal; model preference for text does not prove presence. Beam pruning can still exclude other transcripts. Exact probability of the chosen transcript qualifies that particular comparison rather than proving a globally optimal transcript. No new CAL/FINAL/author-test/native data was exposed; no GPU or Azure resource was needed.

## Next step


## Plain-language explanation

We asked why a reader sometimes invents a character when given an image with no writing. We kept the trained reader unchanged, checked all previous artificial backgrounds, and then repeated identical internal scores to see what adding more positions does.

The original varied-background reader produced text on 3 of 64 background cases with the more thorough decoder. Prediction 1 pass and prediction 2 pass: the exact numbers and all repetitions are retained above. Choosing blank at every position and choosing an empty complete transcript are different calculations. The thorough decoder adds up many possible placements of a character, so several weak possibilities can compete with silence.

This helps explain software behavior; it does not read Voynich or show which historical letters its marks represent. These backgrounds are artificial, and repeating internal scores is not the same as observing a longer manuscript line. Next we will check the probability calculation directly and use that evidence to choose a controlled improvement, keeping practice accuracy and false readings as separate requirements.
