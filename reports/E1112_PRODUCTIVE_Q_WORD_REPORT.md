# E1112 — Productive q factoring does not clear the full-word benchmark

26 October 2026. Frozen outcome **JOINT_NOT_SUPPORTED**; independent audit PASS.

## Plain-language explanation

**Question.** Does generating a remaining word and then optionally adding q
explain complete words better than a compact predictor that directly adjusts
the chance of a q word after y?

**Approach.** Fit four fixed models on other TRAIN physical groups and predict
each complete noninitial word, including its length and stopping probability.
Also generate words along supplied line templates, letting generated endings
affect following words. No target word length or remainder is supplied.

**Finding.** The preceding-y condition helps the productive model, but that
model does not beat the compact boundary-adjusted word predictor by the frozen
margin in any view. The generation checks pass; the prediction requirement fails.

**Why it matters.** The matched-remainder association established in E1109 and
transported in E1111 does not establish that a productive q-decoration mechanism
is the best complete-word explanation. Its extra factorization earns no clear
predictive advantage here. This fixed version is closed without tuning it.

**Limitations.** This is adaptively reused TRAIN, not fresh confirmation. The
models condition on word/line boundaries, roles and initial words. They are
explicit statistical writing laws, not authenticated historical mechanisms.
Related alphabets are not independent evidence. No language or meaning was tested.

**Next step.** Assess a bounded physical q/boundary check on eligible TRAIN
occurrences. Shared transcription conventions remain a different uncertainty;
another mixture-weight, smoothing or seed search would not resolve it.

## Complete frozen comparison

[Protocol](../experiments/E1112_PRODUCTIVE_Q_WORD_PROTOCOL.md). RAW is a proper
half empirical-word/half stopped-order2-unit prior. RAW_QY reweights its exact
first-q mass using the previous-y context. WORD_Q and LOCAL_Q instead generate
a base with first unit other than q and optionally decorate it; each retains
the fixed half-RAW fallback. LOCAL_Q adds the previous-y condition. All models
charge the complete surface unit-word probability, including EOS. Canonical
exceptions receive fallback rather than being excluded; none occur among targets.

Primary gain is LOCAL_Q over RAW_QY, bits per word, equal physical-group weight.
It must exceed .01 with bootstrap lower bound above zero in all four views.

| View | Targets / groups | Primary gain | TRAIN bootstrap range | Token-weighted gain | LOCAL_Q over WORD_Q |
| --- | ---: | ---: | --- | ---: | ---: |
| ZL EVA | 5000 / 43 | 0.003487 | [-0.019470, 0.026782] | -0.029190 | 0.021139 |
| ZL STA | 5000 / 43 | 0.001349 | [-0.022530, 0.025819] | -0.031136 | 0.021974 |
| IT EVA | 12676 / 45 | -0.004198 | [-0.023290, 0.013499] | -0.029489 | 0.018258 |
| IT STA | 12676 / 45 | -0.000558 | [-0.020318, 0.018289] | -0.025401 | 0.019267 |

The primary fails in every view. The secondary preceding-y gain is positive in
all four; its bootstrap lower bounds are also positive, but this cannot replace
the primary comparison. Token-weighted primary gains are negative throughout.
All groups, including negative contributions, remain in the full summary.

Both fixed generation repetitions finish without a 256-unit censor. LOCAL_Q
generates a positive q-rate difference after y versus other endings, exceeding
WORD_Q in every repetition/view. Mean absolute group recurrence errors averaged
over the two seeds are about .0804/.0803/.0827/.0833 for LOCAL_Q versus
.0773/.0745/.0814/.0853 for RAW_QY; all meet the predeclared +.02 allowance.
These coarse diagnostics do not compensate for the failed full-word criterion
or establish that either generator reproduces the manuscript in general.

## Verification, resources and closure

Twelve source-free scientific tests pass. One independent oracle qualification
checks exhaustive toy word probabilities and seeded generation. The independent
audit rebuilds all fitting counts and memberships, verifies 141408 exact
full-word probabilities, replays 282816 generated words in 160 batches and
recomputes 24000 bootstrap contrast draws. No production analysis imports.
Shared equations, source parser and unit definitions remain shared assumptions.

Production completion receipt reports 67.95 seconds (fold progress ended about
66.53 seconds); audit 48.73 seconds. CPU only, within the 900-second/64-MiB caps.
Original source/code/output freezes, exact densities, count snapshots, generated
trajectories, qualification records and source exposure receipt are preserved.
No protected text, new source, cloud, contact, publication or reset. Fixed
full-word factorization **CLOSED**. No intermediate-breakthrough standard met.
