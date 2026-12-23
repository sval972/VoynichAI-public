# E127: Training models and prospective native validation contract frozen

2026-10-01. [Scientific contract](../experiments/E127_prospective_validation_protocol_v1.md), registration, execution/model lock, [verification](../results/E127/v1/validation.json). **No new validation text parsing or scoring has occurred.**

## Frozen question

Does the existing compact q/y diagnostic improve prediction on a reserved manuscript subset? Its pair and smoothing were selected during extensive development, so this is prospective project validation of a fixed diagnostic, not a new language-identification algorithm.

Keep CTX and QY primary and full EDGE secondary. Use the original alpha1/2,strength20, q/y labels and source-specific STA equivalents. Supply adjacent lengths/window position exactly as before. Preserve fitted vocabulary and UNK. No strength, pair, representation, eligibility, threshold or model selection uses validation.

Fit every existing strict training-pool window once, rather than selecting another development draw. This changes fitting budget from E106; the budget policy was registered before fitting and no training-score selection occurred.

## Models and exposure scope

| Config | Fitting windows | Fitting boundaries | Training physical groups |
| --- | ---: | ---: | ---: |
| IT_EVA | 2975 | 8925 | 45 |
| IT_STA | 2975 | 8925 | 45 |
| ZL_EVA | 1165 | 3495 | 43 |
| ZL_STA | 1165 | 3495 | 43 |

Of28 frozen validation groups,18 are permitted. Ten named in prior public-exposure ledgers are excluded as whole physical groups: f4,f7,f8,f25,f37,f45,f47,f73,f84,f104. Their split assignments are unchanged. All permitted pages absent from a source or ineligible under strict-v1 will be recorded, not silently substituted.

Unlocated examples and full-manuscript aggregate literature exposure remain unresolved. The permitted subset is not claimed historically unknown or an external manuscript replication. No final26test group or reserved Arabicbook2 is used.

The primary prediction requires positive pooled occurrence-weighted CTX-minus-QY gain in allfour configs. Known-only scores, full EDGE increments, folio/macroscope summaries, fixed metadata/context summaries and joint-cell contributions are predeclared. Fixed-score resampling is descriptive, not a calibrated population confidence claim. Readiness thresholds are256 windows and10 physical groups per witness; a failed threshold cannot be rescued by adding excluded pages.

## Implementation and verification

Selective page filtering precedes corpus parsing; strict policy and four-word windows remain unchanged. The evaluation executable, verification executable, core modules, source versions, training data and four fitted snapshots are locked by hash. A separate original processed QA ledger is also hash-locked for selective verification; no reserved text from it is inspected before E128.

Thirty-five correctness tests pass, including malformed excluded-page filtering, wrap offsets, uncertainty exclusion, atomic round trips, original target identity, unknown-event handling, normalized distributions and correct pooled/macro aggregation. Independent replay verifies24,840 training boundaries,712 distributions and48,039 rational target probabilities. All7,464 prior artifact hashes pass.

A PowerShell quoting failure occurred before fitting or validation access; the separated commands succeeded without changing scientific choices. The event is retained. Evaluation scripts pass syntax checks; no model result has justified a code or parameter change.

## Next action

Run the single E128 evaluation under this locked contract, then independently verify and preserve every outcome. Once evaluated, these18 groups are exposed and cannot become fresh confirmation for subsequent variants. Main final test remains closed. [Next design](../experiments/E128_design_brief.md).

## Plain-language explanation

We have locked the model before it sees the reserved pages. The small model asks whether the previous word ends in one particular sign, then adjusts the chance that the next word starts with another. Those signs are transcription labels, not known sounds.

We excluded pages directly discussed in earlier clues and papers where their identity was recorded. We cannot erase broader prior knowledge of the manuscript, so we are stating that limitation openly.

Next the model gets one fair test on the permitted reserved pages. A success would strengthen a real predictive regularity; a failure would be valuable too. Neither outcome by itself identifies a language or translates a word.
