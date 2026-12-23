# E106 design brief: fixed q/y compression

E105 identifies a concentrated but cancelling contribution around literal ending y and initial q. Test whether this fixed relation can reproduce much of the E017 full-edge prediction gain without selecting new pairs. Restrict native sources to already exposed strict IT/ZL EVA/STA. Preserve all80 existing budget512 fits/evaluations and their target vocabulary.

Proposed models share E017's CTX baseline. YEND replaces the full preceding-ending category with a binary indicator of the documented y unit. QY adjusts only the probability of the documented q unit, based on that ending indicator, and rescales the other CTX probabilities proportionally. Use backoff20 with no tuning. For STA require exact E008 code/spelling resolution. Include constructed probability-normalization/unknown-target tests and independent count/probability verification.

Primary contrasts: CTX minus QY; QY minus EDGE losses; CTX minus YEND; QY minus YEND. Preserve signs across every fold. No new words, holdouts, source selection or pair search. Treat this as an adaptive-development mechanism restriction, not independent confirmation. If QY succeeds, the next question is where the relation is localized, not a translation claim. Freeze exact equations, predictions and absent-q handling before execution.
