# E220 — Exact higher-order key scoring

2026-10-04. All six registered mathematical gates pass. No source or manuscript text is used.

## Question and method

E218's unknown-key benchmark exposed both search and objective failures. Before changing the objective, this experiment qualifies a sparse exact character-context calculation. Order 2 uses a first-character weight followed by adjacent-pair weights. Order 3 uses a first-character weight, first-pair weight and then overlapping triple weights. Separate stream boundaries are preserved. Scores and letter-swap ratios are exact rational numbers; repeated symbol IDs in an affected term are counted once. The older E217 kernel is unchanged.

The fixed search accepts only strictly improving swaps, chooses the maximum exact ratio and uses the lexical pair to break ties. Its 100-step cap and incomplete status remain explicit. A local optimum is not a global optimum or a correct key.

## Results and verification

All **9,864 small-alphabet ratios**, **48,576 23-symbol ratios**, and **3,288 small searches** reproduce independent literal per-position scores and exhaustive small-key move choices. Twenty scientific fixtures pass. Every accepted small-search move strictly improves, no key repeats, and every endpoint has no better one-swap neighbor.

Every order-2 ratio and small trajectory reproduces the sealed E217 artifacts exactly. Global toy endpoint failures by order: **{'2': 0, '3': 60}**. Globally tied query/start records by order: **{'2': 996, '3': 1032}**. These are dependent generated diagnostics, not independent observations or unknown-key recovery rates. The larger alphabet evaluates ratios only, without a global-search claim.

The verifier imports neither production n-gram kernel nor its counting helper. It independently scores each translated position and enumerates the six toy keys. Arbitrary rational test weights need not be normalized probabilities. Both guarded phases finish successfully without physical storage events. Results, full trajectories, maximizing-key lists, protocol, code and source hashes are retained.

## Limits and next step

Correct arithmetic alone does not fix a deficient objective or a search that stops at a poor local optimum. No true encryption key, language identification, native/CAL/FINAL exposure, GPU, Azure, reset or publication occurs here. E221 will use the already permitted E212 context prefixes to rescore the fixed E218 endpoint keys and audit true keys. Adding a known correct key is an objective diagnostic, never recovery by a solver.

## Plain-language explanation

**Question.** Can we reliably score proposed letter assignments using three-character context?

**Approach.** We checked every letter exchange against a complete recalculation, and checked small searches against every possible assignment.

**Findings.** All calculations agree exactly, and the new method reproduces the older calculation when given the same two-character context.

**Limitations.** This proves the calculation works. It does not show that the score prefers the correct reading or that a search can find it.

**Next step.** Test whether the richer score prefers the known correct keys over the wrong keys from our previous controlled experiment.

[Protocol](../experiments/E220_exact_ngram_key_protocol_v1.md), [summary](../results/E220/v1/summary.json), [independent audit](../results/E220/v1/validation.json).
