# E209 — Count feedback on the historical practice reader

2026-10-04. Fixed endpoint, full independent replay complete. The registered improvement and joint engineering gates **fail**.

## Question and fixed comparison

E198's wider image context improved the small practice reader, but omissions remained common. E209 tests a fixed one-quarter penalty on the squared difference between expected collapsed CTC output length and the supplied target length. The penalty uses the independently qualified E207 formula and E208's explicit two-transfer precision graph. It is a mean-length constraint; it does not specify character identity, order, or guarantee the length of the selected decoding.

Four fresh, identically initialized 7,696-parameter, 15-column-span readers compare paired versus wrong-paired labels with penalty zero versus one-quarter. The unchanged 176 FIT lines, 92 original plus 84 added, four sources, 528 width views, 32 opaque classes, punctuation/spaces, balanced sampling, seed 191003 and 80 generated blank backgrounds remain fixed. Exactly 600 rounds produce 38,400 updates per arm, 153,600 total. Only endpoint 600 is evaluated using greedy and beam32 decoding; no language model, checkpoint, coefficient or threshold is selected from outcomes.

These are previously explored external practice sources. No CAL, FINAL, unselected, author-test or native manuscript text enters training or design. Source labels are documentary practice targets, not certified physical glyph truth.

## Registered outcomes

Count penalty lowers paired beam error in EACH source: **FAIL**, only one of four improves. Paired labels beat wrong-paired labels in EACH source for BOTH objectives: **PASS**. Count-penalty beam CER <=50% in EACH source: **PASS**. All 80 generated backgrounds empty in BOTH decoders: **FAIL**, one prospective Gaussian background yields one character in each decoder. Joint: **FAIL**.

| FIT source | Zero penalty CER% | Count penalty CER% | Change, percentage points |
|---|---:|---:|---:|
| fit01 | 35.214827 | 35.130581 | -0.084246 |
| fit02 | 45.454545 | 48.437500 | +2.982955 |
| fit03 | 43.402778 | 43.865741 | +0.462963 |
| fit04 | 18.340611 | 20.524017 | +2.183406 |

The equally weighted source mean rises from 35.603190% to 36.989460% (1.386269 percentage points). The absolute <=50% FIT gate remains too weak to certify a reliable reader. One paired-count FIT line is exact under each decoder; this isolated success does not replace the failed gates. Full source, wrong-paired, greedy, original/added and background records are retained.

This negative result rejects the registered improvement prediction for this fixed objective, architecture and training budget. It does not prove that all length constraints fail. Enlarging or retuning the penalty on these results would be an exploratory revision requiring a separate protocol. Neither model is ready for an unseen Voynich transcription claim. E175's qualified natural-blank denominator remains zero.

## Verification

All 81 scientific fixtures pass. Independent reconstruction checks 176 literal targets, 528 source views, 19,200 empty training rasters and all seed tensors. Every one of 153,600 updates, 31 full checkpoint states, 1,024 emission matrices and 2,048 endpoint decodes agrees. The zero objective exactly reproduces E198's 76,800 updates, 31 states and 512 emissions. All 48 metrics, 64 subsets, 4,096 direct graph probabilities and 32,768 pruned-prefix bounds are verified; maximum graph probability difference is zero.

Qualified Torch CTC/Adam, count arithmetic, two-transfer graph and beam algorithm are shared and disclosed. Mathematical independence comes from E207 exhaustive enumeration, E208 independent NumPy gradients, fresh seed/source reconstruction, full replay and direct probability/bound checks. No new storage events occurred during primary or audit runs. No Azure, reset, publication or researcher contact.

## Next step

Preserve the wider-context baseline and failed penalty result. Prioritize known-answer cipher score/channel qualification; reader capacity or additional training would need a new matched protocol and remains separate from decipherment. Do not tune against previously opened CAL sources.

## Plain-language explanation

**Question.** Can telling the image reader how many characters to expect reduce its missing-character errors?

**Approach.** We trained matched readers on the same practice images, with and without this extra penalty, and independently replayed every training step.

**Findings.** The penalty helped one source and hurt three. Average error increased, and the model still imagined a character on one blank image.

**Limits.** These are practice results on already explored material. Recognizing handwriting is only one part of decipherment; this experiment does not read or translate Voynich.

**Next step.** Keep the negative result and test the cipher decoder's known token-formation rules before choosing a new reader experiment.

[Protocol](../experiments/E209_length_feedback_FIT_protocol_v1.md), full metrics, audit.
