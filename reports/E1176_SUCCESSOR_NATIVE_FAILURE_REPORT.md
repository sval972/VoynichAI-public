# E1176 v2 — Successor question remains unanswered after adapter failure

1 November 2026, cycle19 block4. PARKED_NATIVE_ADAPTER_FAILURE.

## Plain-language account

**Question.** Does knowing the preceding whole word improve predictions of the
next complete spelling beyond word frequency, initial-letter calibration and
the existing spelling baseline?

**Approach.** Freeze the comparison, test its probability calculations on invented
examples, qualify both complete procedures at full size, then run once on the
permitted derived TRAIN material. Preserve all leaves and negative predictions.

**Finding.** The native run failed before predicting a word. Its parameter file
stores a probability as the exact fraction `"3/5"`; the new adapter expected a
decimal. Qualification had used decimal probabilities and missed this schema
difference. This is an avoidable qualification gap, not evidence about writing.

**Why it matters.** Probability tests and independent invented-data agreement do
not demonstrate compatibility with every actual source representation. The
scientific question remains unanswered; no favorable or unfavorable lexical
result can be inferred from successful table construction.

**Limits and next step.** Preserve the original failure and fitted tables, retire
unused passes and park this version. Do not rerun, convert the native prior and
continue, backfill a summary, or score a selected partial. Select a genuinely
different permitted question. No intermediate-breakthrough standard is met.

## Frozen design and actual exposure

V1 unused protocol, exact code and owned qualification remain intact. V2 added
the unchanged FULL spelling comparator before native source access because
E1118 already showed empirical word emissions losing to a spelling baseline.
All old owned word records, vectors, filters and comparisons remained unchanged.
Nine scientific checks passed. Full invented phases took43.094/72.058seconds;
forecasts109.641/153.086seconds passed750seconds, projected41.809MB below128MiB.
These are instrument results, not manuscript findings.

V2 freeze commit `945180bbbc` preceded native access. The producer consumed its
one authorized pass on each of the E1151 derived TRAIN model bundle and two
E1165 derived TRAIN frames. All2257lines/19933words/88groups were validated.
All10otherfold frequency/successor tables and support readiness were saved.
At first group construction, `float(prior_A)` raised ValueError. Elapsed4.188s.
No current-word probability, group score, bootstrap, summary, outcome or native
auditor result exists. Successful source identity checks are not an independent
corpus adjudication. Prior raw data/teacher/metadata verifiers were not called.

The three unused auditor passes are retired, remaining0. No protected data,
images, original transcription, external request or nested historical binding
access occurred. Existing closed scopes and original uncertainty remain intact.

Original partial inventory and hashes: `results/E1176_v2/closure.json`.
Original exception: `results/E1176_v2/producer_original_failure.json`.
Authoritative protocol: `experiments/E1176_LEXICAL_SUCCESSOR_V2_PROTOCOL.md`.
Exact frozen inputs/code: `data/metadata/E1176_v2_preregistration.json`.
No producer retry or auditor launch is authorized by these retained artifacts.
