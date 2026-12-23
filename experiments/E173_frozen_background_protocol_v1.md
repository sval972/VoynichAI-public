# E173: Frozen E169 synthetic-background diagnosis

## Registration prerequisites and scope

Require completed E169 v3 scientific validation/seal, E164 singleton numerical controls and LR002 attribution before registration. E172 is a separate literal32-class task and supplies no weights, labels or chosen model here. Read only E169's frozen 600-round endpoint, its recipes, outputs and already exposed 80 synthetic background constructions. No manuscript source or practice text is parsed. All four arms and both decoders remain; no model, case, confidence cutoff or new hyperparameter is selected.

## Fixed objects and predictions

Reconstruct original 64 backgrounds (T40/80/160/320, four frozen families, amplitudes0/8/24/64) and 16 E169 Gaussian constructions using seed169000+10000*T+A. Original four white duplicates remain as construction-level entries. Preserve raster, feature and all320 emission-matrix hashes. Recreate both greedy and beam32 outputs and compare all640 with frozen E169 v3 records, including complete selected-path probabilities and pruned beam lower bounds.

For each finite T-by30 emission matrix retain argmax labels, nonblank frame count, adjacent equal nonblank pair count, collapsed length, minimum/maximum blank-minus-best-other logit margin, exact empty probability, all29 singleton log ratios and exact probabilities for both selected transcripts. A singleton ratio is the sum of contiguous run contributions. Attribute its topology/count formula to Zeyer et al. 2021 Lemma3.11; this is an application/control, not a novel theorem. Blank-dominant frames need not imply an empty summed transcript.

Primary audit prediction requires every reconstructed frozen output to match, every greedy length to equal nonblank frames minus adjacent equal nonblank pairs, every singleton recurrence to agree with independently implemented sequence-graph probabilities within1e-8, all selected probabilities verified and every stored beam mass no greater than exact probability+1e-8. Use all320 matrices/640 outputs, 9,280 singleton values; missing cases fail completion. This is a correctness prediction, not predicted reading/refusal improvement.

Report per arm all80construction counts: all-frame blank, greedy nonempty, beam nonempty, all-frame-blank plus positive singleton ratio, and beam transcript with exact probability above empty. Report all nonempty paired-fine cases in their full80case context. Distinguish local nonblank argmax preference from path-sum preference; neither is actual glyph evidence. The absence of a positive singleton ratio does not prove that no longer transcript can win. No artificial population p-values or independence claim across reused/duplicate constructions.

## Execution and verification

A new source-free diagnostic module has boundedfinite30class/T1..512 contracts, independent tests for collapse identity, blank ties, extreme logits, repeated-label paths and the T4 .8blank/.2letter example. Register hashes of all inputs/module/tests/driver/verifier/protocol before diagnostic matrices or new outcome tables. The exact saved weights and original E169 output bytes remain unchanged.

Independent verification recreates raw raster recipes, scalar coarse/fine features, frozen nonlinear logits, every decoder/selected graph probability, all singleton graphs and all full-ledger aggregates. All prior sealed artifacts and LR002 sources are checked. Preserve any failed attempt with a distinct execution version. No objective, weight update or calibration fitting.

Local CPU expected10–20minutes including independent verification, under15MB, row flush/checkpoint everymatrix, guardedWindowsstorageevents20sec; cap1800seconds after completedmatrix and never pass partial work. Notify before launch. Stop and inform user on new storage errors. No GPU, Azure, closed source, publication, contact or reset redemption. Every report contains a plain-language explanation.
