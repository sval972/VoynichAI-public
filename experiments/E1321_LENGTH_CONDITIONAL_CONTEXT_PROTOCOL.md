# E1321 — Does contextual spelling still help at exact word lengths?

4 November 2026. Cycle 50 block 1. Candidate decision and prospective protocol.

| Candidate | Distinguishing prediction and prior result | Decision |
| --- | --- | --- |
| Context-specific profiles versus constant sign bias at fixed lengths | If local context differences contribute spelling information, FULL should still improve prediction after conditioning. If the earlier advantage is explained by the implied length distribution, EMISSION can match it. E1149–E1151 allowed lengths to contribute. E1316 changed profile sharing while holding component laws fixed. | Select. Both models have an exact length normalization using the existing audited probability routines. |
| Compound signs as the source of local interaction | Compound handling alone predicts little gain on singleton-only sign interactions. E1197 tested that contrast directly. | Park the completed scope. |
| More anchor sizes or grouping rules | Additional calibration might improve cohort prediction. E1319 and E1320 addressed the one-line contrast, and a size grid adds no new mechanism. | Park. |

This comparison holds fixed the original fitted FULL and
EMISSION profiles, priors, first-word marginal and leaf-wide
latent profile. EMISSION keeps the same global contextual
rules and changes class-specific sign preferences with fixed
multiplicative biases. FULL permits class-specific context
interactions. A gain would constrain this particular bias
rival. Relative sufficiency would qualify the interpretation
of the older full-spelling gains. An input or computation
failure closes this exact scope. No external novelty claim.

Use the same 682 ZL and 1,575 IT derived TRAIN pairs as E1316,
the E1150 summary, and the exact E1151 TRAIN model bundle.
The registered parent manifests and bundle bind all file
identities. Verify the paired E1150 and E1155 scopes, original
folds, first-word omission, counts and matching lengths.
Read one file once per phase, 4,516 total. The packet
decompresses in full but the spelling evaluator consumes
only archived likelihoods, word lengths and identity fields.
No raw or protected data, image, acquisition, new fit or
record-level glyph parsing.

Reuse the archived E1150 full spelling probabilities for both
models and E1155's FULL length probabilities. Compute EMISSION
length probabilities with its frozen bias rows and arrival/count
kernels. Producer propagates mass forward using TiltRows.
Auditor applies independent tilted row arrays and the backward
length recursion. The exact observed K and length vectors are
common to both. For each group, mix the class likelihoods
first and subtract the length-only log mass from the spelling
log mass. Verify FULL minus EMISSION before this subtraction
against E1150's archived point gains.

Keep every line and group. The primary endpoint is FULL minus
EMISSION equal-group bits per observed tail glyph, with 2,000
paired group draws and seeds 1321000/1321001. Require both
means above .005 and positive lower bounds for a FULL
advantage. Reverse the signs and bounds for EMISSION. If both
intervals lie inside ±.005, report equivalence at that margin.
Otherwise unresolved. Retain pooled, joint spelling and
length-only contrasts descriptively. No profile or subset rescue.

Verify exact small-case length normalization, conditional
mixtures, input isolation, original baselines and independent
arithmetic. Expected under two minutes and 24 MiB per phase.
Hard caps 300 seconds and 32 MiB. Preserve original failures
and close the exact comparison. Reused TRAIN and related
transcriptions supply a conditional model test, with meaning
and historical cause open.
