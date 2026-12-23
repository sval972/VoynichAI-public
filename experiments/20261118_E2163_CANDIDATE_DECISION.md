# Candidate decision for E2163

| Question | Evidence and decision |
| --- | --- |
| Predict spelling from a stable per-shape page preference versus a serial preference for the latest same-shape spelling. | E2161's reset law misses exact repeats after an interruption. E2162's inventory comparison finds an order effect in IT only. E2096 compares one scalar exact-word page vs local law, and E2097 compares which family a page favors at common shape and familiarity forecasts. The new test keeps the calibrated exact and shape adjacent kernel and all causal shape probabilities equal while varying how past spellings within a shape inform the next. Select. |
| Check more masks or gap cutoffs around E2162. | Both primary support sets passed and the joint result is open. Additional untrained summaries would leave the quantitative page and serial predictions untested. Park. |
| Add a single-sign edit persistence law now. | E2079 shows a miss for a strong fixed-rate edge edit. E2162 finds no positive excess of distinct variants in the common joint test. First test the strongest same-information page and local exact rivals, retaining an absolute variant check. Park. |

Both laws learn the same pair probabilities from the same
fitting/calibration folds. Longer history has different
predictions. A stable page preference cares about counts
and a serial preference cares about the latest spelling.
Compare on complete held forecasts and independently
check repeats of the recent and older spelling and nearby
relatives. A joint supported winner resolves this particular
choice. If both laws are incomplete, keep the outcome open
and use the failed readouts to select a different premise.

Exact strict E008, one producer and one auditor. All prior
pass scopes stay closed. Reuse E2160/E2161 fitted law and
E2096's prediction and estimation components. About one
minute on local CPU, 240 seconds and 768 MiB per phase,
8 MiB result plus 1 MiB checkpoints per phase. No retry or
long source acquisition.

[Protocol](E2163_PAGE_VERSUS_VISIT_MEMORY_PROTOCOL.md)
