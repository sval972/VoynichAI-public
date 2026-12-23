# E127/E128: Prospective native validation contract, v1

Registered2026-10-01 before any validation feature design, parsing or scoring. E127 prepares training models/code/contract; E128 is the single locked validation evaluation. Final26test groups, exposed Arabicbook2 and all native decoding remain closed.

## Scope and source roles

Preserve47/28/26 physical-group split. Training: all existing E107 strict IT/ZL four-word pools, separately EVA/STA, no fit-budget/seed sweep and no training-score model selection. Use every stored pool window once for fitting; this differs from E106's512-window development draws and is explicitly a deployed fixed model with more fitting data.

Validation primary scope: frozen validation groups excluding every named validation physical group in stored manuscript exposure registries. At registration read metadata only, never native validation content. Include all remaining group's pages represented in each primary source; absent pages and eligibility losses are recorded. Unknown/unlocated public literature aggregate exposure remains unresolved: do not claim historical ignorance or external independent manuscript replication.

E128 filters native physical page records by frozen allowed pages before corpus parsing. Only selected validation pages reach text_view/strict policy. Preserve source lines, uncertainty, exclusions, tail tokens and unit conversion provenance. Do not parse excluded validation or final-test text. Strict-v1 exactly as established; eligible P0/P1 lines with certain lowercase tokens and existing exclusions. Sort eligible loci lexically by locus_id as existing training views. Nonoverlapping four-word windows start0,4,8 within each line; tails excluded and counted. No cross-line/page/group windows.

## Frozen task and models

Configs IT_EVA,IT_STA,ZL_EVA,ZL_STA. Existing UnitMap/scoped rules and reversible conversions unchanged. Each window supplies3 targets: next initial unit, conditioned on previous/target lengths capped3 and internal window boundary position0..2. Word length is supplied; this is not unconstrained next-character prediction or proof of genuine historical word boundaries.

Models CTX,QY primary; full EDGE secondary only. Original alpha1/2 and strength20. QY uses previous word's literal y/A2 ending flag to change only q/D1 event probability; non-q proportions retained. Model vocabulary fitted on training only; UNK retained in primary losses and never interpreted as q. Unknown-target and known-only scores are reported separately, along with unseen context/edge/binary cells. No pair/strength/context/threshold, vocabulary, final-form or direction changes. Freeze four fitted snapshots and all evaluation/source/module/script hashes before E128 starts. Serial replay from snapshots must match fitting counts.

## Predictions and reporting

Primary prediction: pooled occurrence-weighted CTX-minus-QY mean gain strictly positive in every config on the allowed validation subset. Success requires allfour; equality or missing readiness counts as not supported. This is a sign prediction, not a probability/significance/decipherment claim.

Secondary fixed summaries: CTX-minus-EDGE and QY-minus-EDGE; known-only losses/gains; all physical-group means and positive counts; macro-folio means; per-context and four y/q joint-cell contributions with actual denominator; predefined Currier A/B/unknown and illustration-category I metadata groups using existing page/effective codes (retain unknown/mixed), with no outcome-selected subgroup/threshold. Display every category present, including small ones, without treating them as independent replications.

Descriptive fixed-score folio resampling:2000 draws with replacement from contributing physical groups perconfig, seed SHA256 first16bytes of E128-v1|CONFIG|folio-bootstrap, big-endian. Report pooled and macro-folio percentile2.5/97.5 intervals as conditional resampling diagnostics, not calibrated population confidence. Models stay fixed in this resampling; all four configs share the same manuscript and source history.

Readiness requires at least256 evaluation windows and10 contributing physical groups for each witness, with complete atomic conversion where eligible. If insufficient or conversion fails, record unready without adding excluded pages or changing policy. No score rescue; final test remains untouched. Individual eligibility/metadata observations after the freeze can be described as results but cannot redesign this evaluation.

## Verification and failure handling

Before E128: meaningful selective-page/heldout-exclusion, wrapped-locus, strict-eligibility, window/target identity, unknown-event, q-event normalization and prediction-fixture tests; independent full training integer-count/Fraction replay; hash contract and source/model/code. No validation count inspection to choose parameters.

E128 writes started/exposure record before parsing; preserves complete selected-row/eligibility/window/prediction ledgers and exact source provenance. Check every fitted snapshot unchanged, independent source/window extraction, all target probability distributions, score aggregates/resampling seeds and prior seals. Preserve failures and specification deviations as new versions; do not edit frozen scientific choices after results. No new final test or Arabic exposure.

