# E186 — Simple symbols learn; changed geometry remains difficult

2026-10-03. An adaptive engineering diagnostic using invented images and opaque symbol IDs. No manuscript translation or historical glyph claim.

## Question, fixed training and results

E177's historical practice reader failed its registered performance predicates. E186 asks whether the same coarse local and recurrent architectures can learn a much simpler visual task with certain answers. Four invented symbols use separate horizontal bands, without assigning them sounds or language. FIT contains24wide-spaced sequences (52reference labels); two probe sets contain all64ordered triples (192labels each), with full target sequences disjoint fromFIT but shared symbols/substrings. One probe uses training-like width and spacing; the other changes both width and gaps. There are11white and11artificial-noise empty controls.

Two fixed Adam rates .01/.001 for each architecture share initialization within architecture. All four arms run300rounds/14,400updates each, using onlyFIT and matched white empty images. The endpoint is fixed, with no probe-driven fitting or checkpoint selection. RealCTCloss is normalized by target length and emptyloss by frames with coefficient4. Parameter counts are4688recurrent and4704local; architecture/initialization differences prevent a pure causal recurrence comparison. Greedy decoding only.

| Arm | Set | Lines | Reference labels | Edit errors | CER | Exact lines | Empty decodes |
|---|---|---:|---:|---:|---:|---:|---:|
| recurrent_010 | FIT | 24 | 52 | 0 | 0.000000000 | 24 | 0 |
| recurrent_010 | PROBE_wide | 64 | 192 | 0 | 0.000000000 | 64 | 0 |
| recurrent_010 | PROBE_variable | 64 | 192 | 59 | 0.307291667 | 17 | 1 |
| recurrent_010 | EMPTY_white | 11 | 0 | 0 | n/a | 11 | 11 |
| recurrent_010 | EMPTY_noise8 | 11 | 0 | 0 | n/a | 11 | 11 |
| recurrent_001 | FIT | 24 | 52 | 0 | 0.000000000 | 24 | 0 |
| recurrent_001 | PROBE_wide | 64 | 192 | 2 | 0.010416667 | 62 | 0 |
| recurrent_001 | PROBE_variable | 64 | 192 | 52 | 0.270833333 | 20 | 1 |
| recurrent_001 | EMPTY_white | 11 | 0 | 0 | n/a | 11 | 11 |
| recurrent_001 | EMPTY_noise8 | 11 | 0 | 0 | n/a | 11 | 11 |
| local_010 | FIT | 24 | 52 | 0 | 0.000000000 | 24 | 0 |
| local_010 | PROBE_wide | 64 | 192 | 0 | 0.000000000 | 64 | 0 |
| local_010 | PROBE_variable | 64 | 192 | 46 | 0.239583333 | 27 | 1 |
| local_010 | EMPTY_white | 11 | 0 | 0 | n/a | 11 | 11 |
| local_010 | EMPTY_noise8 | 11 | 0 | 0 | n/a | 11 | 11 |
| local_001 | FIT | 24 | 52 | 0 | 0.000000000 | 24 | 0 |
| local_001 | PROBE_wide | 64 | 192 | 0 | 0.000000000 | 64 | 0 |
| local_001 | PROBE_variable | 64 | 192 | 54 | 0.281250000 | 21 | 1 |
| local_001 | EMPTY_white | 11 | 0 | 0 | n/a | 11 | 11 |
| local_001 | EMPTY_noise8 | 11 | 0 | 0 | n/a | 11 | 11 |

All four arms pass their registered joint predicate:24/24FIT exact, wide-probe CER<=.05 and all white empty controls decode empty. Three arms read all64wide probes exactly; recurrent.001 makes2edits over192labels. All noise controls also decode empty, a fixed secondary observation rather than a test of real blank paper.

Changing geometry increases errors to46–59over192labels (23.96–30.73%), with17–27of64lines exact. Lower rate does not uniformly improve this stress test: recurrent.001 is better than recurrent.01, while local.01 is better than local.001. These are all reported outcomes, not a selected recommendation based on CAL. Width and gap changes are combined, so this does not isolate their separate effects.

## Verification and interpretation

31scientific fixtures pass. Independent construction verifies174rasters/features. Separately written derivative and Adam formulas replay all57,600updates, saved losses/norms and all16full parameter/moment/step checkpoints bit-exactly. Seed initialization and low-level CTCgradients are shared qualified primitives; replay is not a second independent RNG or a full second derivative engine. Separately explicit CTCgraph sums check1,392reference/selected probabilities, greedy/editmetrics and all predicates against the frozen1e-10probability tolerance. Guards report no new storage errors; training took about60seconds, shorter than the conservative advance estimate.

The numerical reader can learn this simple known-answer task at both rates. That weakens a claim that E177failed simply because learning is impossible in this implementation. It does not explain E177's actual failure: narrow idealized band symbols, short lines and certain labels differ substantially from handwriting, support masks, uncertain glyphs and long historical lines. The geometry stress failure motivates source-faithful geometry checks, not fitting or selecting on already exposedCAL. White/artificial-noise refusal does not certify real paper refusal. No native/global corpus, historical pixels or new external sources were used. OriginalE177failure and E174poorCAL results remain unchanged.

## Plain-language explanation

**Question.** Can our image-reading software learn easy symbols whose correct answers we know?

**Approach.** We invented four simple shapes, trained on short strings, and asked the readers to read new strings. We also changed the shapes' widths and spaces and showed them blank images. We checked every training step independently.

**Findings.** All four readers learned the easy task, and almost all new strings with familiar spacing were correct. Changing width and spacing caused many mistakes. The basic learning machinery works on this task, but its reading is sensitive to how the image is laid out.

**Limits.** These shapes are much easier than real handwriting. Passing this test does not mean we can read Voynich symbols or that any sound, word or language has been identified.

**Next step.** Preserve these results and investigate geometry before more historical reader optimization. In the structural research lane, first qualify nested line/page repetition controls with invented texts, then separately register a TRAIN-only manuscript test that distinguishes line vocabulary from immediate word order.

[Protocol](../experiments/E186_source_free_learnability_protocol_v1.md), [validation](../results/E186/v1/validation.json), complete metrics, [next design](../experiments/E187_design_brief.md), [E177negative result](E177_RECURRENT_FIT_REPORT.md).
