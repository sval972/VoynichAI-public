# E104 design brief Conditional label references for boundary prediction

E103 extends the fixed predictor contrast but does not separate finite fitting penalties from structural dependence. Use saved fitting count snapshots and evaluation examples, avoiding new corpus exposure or hyperparameter changes.

Propose a bounded diagnostic at512 fitting windows, repetition0 of all five source-group folds. Include IT and ZL strict, each EVA and STA, plus both new E103 sources. This selection is fixed by provenance, not favorable individual draws. Keep all original U/CTX/EDGE settings.

Reconstruct fitting rows from saved (previous-ending, length/position context, target) counts. Shuffle targets separately within each exact length/position cell, independently in fitting and evaluation rows. This preserves target marginals within each cell, fitting vocabulary, source-specific covariates, sample sizes, and the unknown-target count. It breaks some associations between previous ending and target while retaining the stated controls. It is a conditional reference for predictor behavior, not a consistent synthetic sequence of whole words or a historical generator.

Freeze deterministic row order, seeds,99 references and actual index0 before generation. Refit EDGE on each shuffled fitting table; do not score with an unchanged actual EDGE fit. U/CTX count tables and total evaluation losses should be invariant under these shuffles, giving a useful correctness certificate. Report movable-label support and exact ties: small/constant cells can leave the comparison partly fixed.

Compare actual gain with the complete finite-reference distribution for each fold and aggregate source mean. Use exact rational probability products for ranks if feasible; label ranks as conditional development diagnostics, not calibrated population p-values. A negative raw gain may still exceed references. Do not describe actual-minus-reference as an unbiased information estimate or erase negative raw results.

Validate independent reconstruction, source/input hashes, every model count/probability, label-cell marginal preservation and source coverage. Preserve all sources and outcomes. No new native text, model tuning, language ranking or main holdout. Register final numerical protocol before executing. CPU minutes with per-source/fold checkpoints and a bounded output budget; notify if execution will be longer.
