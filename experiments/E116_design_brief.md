# E116 Frozen calibration prediction on Arabic medical prose

Use the established U/CTX/EDGE predictor unchanged, with128/512 fitting windows,64 calibration windows and16 deterministic draws per qualified view. FIT comprises source books3,1,4; only calibration book5 may be opened under the frozen evaluation. Evaluation book2 remains closed. Native holdouts and local q/y tuning remain closed.

Register prediction that the mean CTX-minus-EDGE gain at512 exceeds its128-window counterpart in each view. Raw gain sign has no directional prediction. A positive Arabic gain would constrain claims that the sign is unique to Voynich; a negative gain establishes only this finite control result. Either outcome is retained. Known-target and coverage results are sensitivity diagnostics, not alternative winners.

First prepare calibration pools with exactly frozen E115 processing. If either view has fewer than64 windows, stop that view without substituting text. Fit/evaluation source groups remain disjoint. No native refit. Repeated draws overlap and are not independent corpus replications. The fitting-group count differs from E017/E103; any contextual comparison must state that limit. Preserve exact draws, vocabulary, counts, probabilities and losses, and replay independently before interpretation.
