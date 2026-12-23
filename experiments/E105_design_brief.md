# E105 design brief Attribution of the fixed boundary prediction gain

After E104, do not keep adjusting the reference family or predictor to obtain a preferred sign. Localize the already measured predictive gain to observed symbols and contexts, using only saved probability records.

Use all80 saved512-window evaluation draws for the six E104 source/representation configurations, not only the first repetition. This is descriptive attribution on reused development examples, not a new fit or independent test. Decompose each actual per-boundary log2(P_EDGE/P_CTX) by previous ending, next beginning, their pair, and length/position context. Preserve both positive and negative contributions, counts, known/unknown status and fold variation. Contributions must sum exactly to the original aggregate within floating tolerance; never average rare-cell rates without occurrence weights.

Report top groups by a frozen ranking rule with complete tables retained. Use codepoint or STA-unit labels exactly as observed, with source-specific STA spellings from the pinned unit map solely for readability. No sign merging, phonetic meaning or letter identity inference. Explicitly label repeated evaluation occurrences versus unique manuscript tokens.

The earlier generator lineage motivates a predeclared native-EVA q-target versus other-target and y-ending versus other-ending panel. These are literal transcription conditions, not Hebrew sound values. Do not transfer this literal-character split to differently segmented STA units without a separately specified rule. No ablation or causal attribution follows from a large loss contribution: the fixed model, prevalence and backoff probabilities jointly determine it.

Register source selectors, ranking/conservation rules and unknown handling before aggregation. Correctness tests should cover cancellation, weights, unknown buckets and cell/fold totals. Verify directly against saved predictions and source summaries, preserving prior hashes. Use the result to identify a bounded mechanism discriminator rather than another score acceptance threshold. No native text opening, new model, main holdout, GPU/Azure or long job expected.
