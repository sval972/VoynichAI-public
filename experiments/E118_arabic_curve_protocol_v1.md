# E118: Frozen Arabic learning curve

Registered2026-10-01, after E116/E117. No new source exposure; calibration book5 remains developmental, book2/native holdouts closed.

Fit the unchanged U/CTX/EDGE predictors (alpha0.5,strength20) at32/128/512/2048/8192 four-word windows, both E115 views, all16 original E116 evaluation draws. Reconstruct each original E116 fitting sample512 in its random order using its frozen seed. Continue that RNG, sample7680 from the ascending remaining pool indices, append; use sorted nested prefixes for fitting. Budget128/512 models, predictions and scores must exactly match E116. Keep64-window evaluation indices and order identical at every budget; all3 targets/window.

Prediction: mean absolute CTX and EDGE loss at8192 is below512, separately in each view (four inequalities). No monotonic gain prediction; observe the gain trajectory and draw ranges. Report U loss, known-only gains, vocabulary size, nominal extra parameters, unknown rates, unseen control/edge/ending counts. These are overlapping developmental draws, not16 independent experiments; min/max are descriptive ranges, not confidence intervals. No feature, smoothing, pairing, vocabulary-policy or reference-family tuning. One edited work and fixed book-role shift limit generalization. Views contain different text.

Verify draw reconstruction/uniqueness/nesting, original E116 exact equality, all count snapshots, rational probabilities/losses and aggregate arithmetic. Test new draw helper correctness. Expected CPU under2minutes, under100MiB; checkpoint each view, no GPU/cloud. Preserve failures. After this experiment close this Arabic learning-curve tuning branch; synthesize methods evidence and choose an independent next branch.
