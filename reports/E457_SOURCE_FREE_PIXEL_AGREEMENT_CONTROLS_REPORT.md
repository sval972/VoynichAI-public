# E457 — Pixel evidence controls accept true maps and refuse ambiguity

K1–K4 pass. Three known maps accepted; five blank/unrelated/wrong/ambiguous controls refused. Every case has128fixed32-square source patches in6odd cells. Correlations are image-similarity measures, not confidence probabilities or linguistic evidence.

| Case | Candidate cell score | Paired cell gap | Decision |
|---|---:|---:|---|
| positive_exact | 0.9815700071171802 | 0.9886228271373341 | ACCEPT_PIXEL_AGREEMENT |
| positive_warped | 0.9655066478772717 | 0.9543440271325275 | ACCEPT_PIXEL_AGREEMENT |
| positive_coarse | 0.8899657769488203 | 0.8945553782576957 | ACCEPT_PIXEL_AGREEMENT |
| negative_blank | -1.0 | 0.0 | REFUSE_PIXEL_AGREEMENT |
| negative_unrelated | 0.028832028142296608 | 0.016410796541380293 | REFUSE_PIXEL_AGREEMENT |
| negative_wrong_pose | 0.007141787361817733 | -0.006888965047773166 | REFUSE_PIXEL_AGREEMENT |
| negative_rotation180 | 0.026314920217535013 | 0.04003943972885743 | REFUSE_PIXEL_AGREEMENT |
| negative_periodic_ambiguity | 0.9969218802503228 | 0.0 | REFUSE_PIXEL_AGREEMENT |

Repeating-pattern candidate score0.996922 would look persuasive in isolation; its alternative location is equally good, paired gap0, so the fixed method refuses unique-position evidence. Blank score−1is an undefined-patch sentinel, not measured anticorrelation. Positive coarse-reference score0.889966still passes the registered0.60score/0.30gap gates. No thresholds/poses/patches changed after values.

Patches lie wholly in odd geometric cells; eligibility fixed from source only, >=512of1024pixels. Brightness-normalized Pearson sampling uses all eligible pixels, with bilinear target lookup. Missing pixels or zero variance become undefined score−1; all patches remain. Cell medians handle uneven counts but overlapping patches remain dependent; no significance, independent-sample or probability claims. Shared worlds are controlled variants, not independent empirical samples.

Eight fixtures pass including12,800exhaustive binary bilinear checks. Completed outputs bound before audit. Separate scalar sampling/centered-sum correlations/selection/group medians/gates reproduce2,097,152samples and2,048patch correlations, maximum discrepancy9.47e-12<=1e-10. Synthetic generator/Pillow decoder shared; scalar sampler/correlation/statistics separate. Producer body3.58seconds/run guard7.21seconds/audit15.01seconds, no physical storage events. No native values/views, protected/class/transcription features, GPU/Azure/network/contact/publication/reset.

Inference: software and declared limited controls qualify one separately registered native pixel check. Limits: synthetic background subtraction/photometric changes, small world set, fixed alternate pose, overlapping patches and uncalibrated native processing/version. Native fit history/source reuse must be disclosed; passing new pixel evidence does not retroactively pass E456keypoint gates or certify original ink boundaries.

Next E458: unchanged E456TRAIN working pixels/support and frozen low-support pose, fixed+64target-pixel alternative, published nominal map as secondary comparison. Keep all cell scores/undefined records; no new fitting, pose/mask search, protected evaluation or original-outline transfer in the check.

## Plain-language explanation

**Question.** Can a picture-similarity check reject convincing but ambiguous matches?

**Approach.** We tested known locations, degraded references, wrong locations and repeating pictures. A match had to beat a fixed alternative, not just score highly.

**Findings.** All three known maps passed and all five negative or ambiguous examples were refused. A repeating image scored almost perfectly but was refused because another location was equally good.

**Limitations.** The tests are controlled examples. Real processing differences may still defeat the method, and similarity scores do not identify letters or translate words.

**Next step.** Test the frozen manuscript candidate using these unchanged rules, retaining either outcome.

[Protocol](../experiments/E457_SOURCE_FREE_PIXEL_AGREEMENT_PROTOCOL.md), [summary](../results/E457/v1/summary.json), audit.
