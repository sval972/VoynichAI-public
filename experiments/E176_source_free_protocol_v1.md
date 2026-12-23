# E176: Source-free bidirectional reader numerical qualification and CPU timing

## Frozen purpose and chronology

Qualify the pre-CAL architecture in [version 2](E176_recurrent_design_brief_v2.md), preserving its original proposal, 12 earlier fixtures and dated implementation. No manuscript pixels, labels, archive features, CAL measurements or native/FINAL material enters this numerical experiment. Passing establishes software mathematics, not reading accuracy. Bidirectional recurrence and CTC are established methods: [Schuster and Paliwal, 1997](https://deeplearning.cs.cmu.edu/S22/document/readings/Bidirectional%20Recurrent%20Neural%20Networks.pdf) and [Graves et al., 2006](https://www.cs.toronto.edu/~graves/icml_2006.pdf). We check selected methods/formalism, not a full literature replication or algorithm novelty.

## Exact mathematical grid

Use float64 tanh recurrence, zero boundary states, five parameter arrays Wf/Uf/Wb/Ub/Wo and the final constant input feature as bias. Input/hidden/time combinations: (2,1,1), (3,2,3), (5,3,7), (41,24,16), (81,18,33), (41,24,512), (81,18,512). For each use seeds 176101,176102,176103; generate nonbias features from normal(0,0.2) and set final column to1. Initialize unchanged module policy with seed+1000. Targets [],[30] and, for T>=3, [31,31],[30,31,30]. Thus 21 distinct inputs/initializations and 78 objective cases. Empty objective factor4/T; nonempty factor1/target length. No optimizer fitting to manuscript data or hyperparameter selection.

Independently recompute forward recurrence with scalar sums, full backward gradients for every coordinate, CTC state-graph probabilities and logit gradients by independent forward/backward state messages. Compare all model parameter/input gradients to the implementation. Additionally check one seeded unit joint parameter-direction and one unit nonbias-input-direction central difference per objective, epsilon1e-5. Maximum normalized discrepancy <=1e-6, with absolute denominator max(1,|a|,|b|); scalar forward/gradient tolerance1e-10; graph loss tolerance1e-8. Exhaustively enumerate all 32^T paths for T<=3 and compare selected target mass. Infeasible/empty/repeated/mutation/dimension/time-reversal/optimizer replay contracts remain covered by 148 fixtures (143 existing plus five independent audit fixtures), including the existing 12 recurrent tests.

## Archive and timing

Archive every generated input/parameter, every exact analytic objective/gradient/input gradient, directional checks and scalar independent verification. CPU timing uses only synthetic 41/81 feature vectors at T=16,128,512 and hidden24/18; three warmups then five measured objective-and-Adam updates from deterministic initial states, followed by fixed full-state continuation replay. Timing is descriptive and hardware dependent. Do not infer manuscript convergence from synthetic timing; estimate separate training duration conservatively before registering or launching E177.

Prediction: all 78 numerical cases, independent gradients/probabilities and directional checks agree within registered tolerances; full optimizer state resumes exactly. Any discrepancy fails qualification and prohibits manuscript training pending a preserved, separately versioned repair. No selection of a shorter/easier subset to conceal a failure.

Expected CPU 3–10 minutes including independent verification; under15MB. Save case arrays/records before the next case and all timing states; run under20-second storage monitoring, stop on recurring storage errors. No GPU, Azure, outside-folder cache or publication. Every report includes a plain-language explanation. A separate FIT-only experiment and advance duration/checkpoint notice are required for long training.
