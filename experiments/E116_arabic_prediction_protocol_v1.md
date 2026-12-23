# E116 Frozen calibration prediction on Arabic electronic prose

Registered2026-10-01 before book5 lexical exposure. Only primary Canon0.4.0 and frozen E115 views. FIT=books3,1,4; CALIBRATION=book5; EVALUATION=book2 remains closed. Native text/holdouts and q/y tuning remain closed.

Model: unchanged E017 U, CTX, EDGE, alpha0.5 and backoff strength20. Target is next initial codepoint, feature previous final codepoint, controls capped adjacent lengths at3 and position0/1/2 in four-word window. No Arabic-specific feature. Vocab fitting only with explicit UNK. Fit budgets128/512 windows, evaluation64 windows,16 draws per view. Each fit uses pooled FIT windows uniformly; book imbalance is retained and reported. The fitting-group count3 differs from earlier5-fold designs.

Sampling seed: first16 SHA256 bytes of E116-v1|VIEW|REP|ROLE interpreted big-endian. Fit sample512 in RNG order; budget128 uses its first128, each selection sorted for model input. Evaluation uses independent seed and sorted sample64. Fit and calibration source groups disjoint. Views have separate pools and draws, so their difference is not a paired editorial effect.

Prepare only calibration pools with frozen E115 processing and ledger. If any view has fewer than64 windows or fit512 fails, stop that view without substitutes or rescue. Freeze code hashes before calibration processing. Preserve draws, model snapshots, exact probabilities, losses and unknown coverage.

Primary prediction: mean CTX-minus-EDGE gain at512 exceeds gain at128 within each view. Direction of raw gain is not predicted. Report signed means, per-draw signs and source-group limits. Positive gain challenges any broad interpretation that natural-language controls must have negative gain; negative gain only supports this finite source/configuration result. No new significance or language-selection claim. Known-only loss and coverage are sensitivity diagnostics with no winner selection.

Verify calibration tokenization/windows from original paragraph fragments and replay every fitted count/probability/loss with integer-rational arithmetic. Expected runtime under2minutes and artifacts under100MiB on local CPU. Stop and preserve failure on any integrity, support or arithmetic issue. No cloud/GPU/new download.
