_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Internal methods-paper outline — E021

Working title: **Reference and representation sensitivity in boundary statistics of an undeciphered manuscript**

Status: internal outline; not a novelty claim, finished manuscript or submission. No author list or venue selected.

## Plain-language explanation

A possible paper would show how the answer changes when we change the measuring tool. It would explain what remains stable, what reverses, and why predicting text is different from understanding it. Failed controls and data-preparation limits belong in the paper too.

## Proposed argument and structure

1. **Question and prior work.** Ask which conclusions about boundary structure survive explicitly stated representations, reference scopes and predictive budgets. Credit prior entropy, unit, edge and neighboring-similarity research; link the [E021 source audit](../literature/notes/E021_prior_art_audit.md). Avoid an expansive decipherment introduction unsupported by the actual results.
3. **Methods.** Distinguish raw plug-in MI, raw-minus-reference contrast and excluded-group predictive gain; give the approximation-error identity from [E016 methods](../literature/notes/E016_reference_methods.md). Describe observations held fixed across WINDOW/SEGMENT/GROUP/POOLED and every fixed predictor/smoothing choice. Define sampling units and explain why sample percentiles are not population confidence intervals.
4. **Results, primary sequence.** E016 historical sign reversal on fixed observations; native-minus-historical stability within the bounded reference family; E017 fixed-model prediction with full losses and negative folds; synthetic alphabet/budget warning. Show every alternative, not only the favorable representation.
5. **Historical interpretation check.** E013 paired marked spans and E014 placement restrictions clarify what abbreviation evidence can and cannot show. E018-E020 source-route and failed-support findings demonstrate the limits of broadening the control. No historical family is excluded.
6. **Discussion.** State that stability under a bounded method family is useful but not an explanation of the manuscript. Separate source specificity, representational ambiguity, approximation bias, conditional-null assumptions and adaptive exploration. New E022 outcomes, if pursued, require a separate section and may warrant a separate paper rather than scope inflation.
7. **Reproducibility and limitations.** Ship fresh-output reproduction paths and checksum verification without destructive canonical reruns. Include failed versions, local-only licensed source acquisition recipes and full seeds. Independent code checks are not independent historical judgments.

## Candidate exhibits

- Main Figure 1: E016 observed-pair-fixed scope comparison ([sealed report](../reports/E016_REFERENCE_SCOPE_REPORT.md)).
- Main Figure 2: E017 predictive gains, fold/sampling variation and synthetic calibration ([sealed report](../reports/E017_MATCHED_PREDICTION_REPORT.md)).
- Table 1: source/unit/reference/model definitions and observational unit.
- Table 2: claim/evidence/limits, adapted from [E021 report](../reports/E021_EVIDENCE_SYNTHESIS_REPORT.md).
- Supplement: E013/E014 alignment and mutable-pair counts, E019/E020 readiness failures, all negative cases and artifacts. Existing figures are internal candidates, not publication-ready re-layouts.

## Reproduction entry points and preserved artifacts

Read each frozen protocol before using its tools. Current audits: `tools/verify_reference_scope.py`, `tools/verify_matched_prediction.py`, `tools/verify_casebooks_inventory.py`, `tools/verify_casebooks_readings.py`. Each audit must preserve original logs on repeats. Their canonical results and report manifests are under `results/E016`, `results/E017`, `results/E019`, `results/E020`. Older E005-or-earlier verifiers must not be rerun in place because they can replace pinned logs.

E021's exact claim selectors and provenance are machine-readable. Every manuscript claim should resolve to a sealed result; every historical/prior-art claim needs a primary citation with access depth. The current outline intentionally contains no invented abstract result or hypothetical successful experiment.

## Gates before submission

- Resolve closest-work artifact version and complete relevant prior-art review; formulate a contribution that is specific and not already established.
- Choose a frozen confirmatory endpoint and validate it appropriately, or explicitly write a development-only replication/measurement paper with correspondingly limited claims.
- Broaden/source-justify historical comparisons if the paper makes cross-source claims; otherwise narrow its scope.
- Obtain independent scholarly review of source assumptions and statistical design, audit the release and licenses, and transparently document AI assistance and human responsibility.
- User authorization before publication, submission or contacting others. No such action has occurred.
