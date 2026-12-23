# E217 — Exact ordered-bigram key-search calculation

2026-10-04. Source-free mathematical qualification passes all six registered gates.

## Objective and scope

A bijective key assigns model letters to abstract symbol IDs. The score multiplies a start-letter weight for each nonempty stream and ordered adjacent-letter weights within that stream. It preserves positions and stream boundaries. Exact rational weights and integer counts determine every comparison; no unmapped deletion, anagram, floating approximation or language acceptance is introduced.

Swapping two assignments changes only their start counts and pair counts incident on either symbol. The kernel computes that exact score ratio. Deterministic steepest ascent chooses the strictly improving swap with maximum ratio, using the first lexical pair on ties. Equal-score moves are not accepted. Each step is saved; a capped unfinished run cannot claim convergence. A converged point has no better one-swap neighbor, which does not imply the global optimum or the true encryption key.

This is a new ordered-character objective, distinct from the earlier dictionary/anagram objectives and external floating trigram capacity kernel. The generated weight profiles are arbitrary positive scores, not necessarily normalized probabilities. There is no source plaintext or true encryption key in these generated mathematical fixtures.

## Registered results

All 4,932 small-alphabet swap ratios and 24,288 complete 23-symbol swap ratios equal independently translated, per-position full-score ratios. The small grid covers 137 stream configurations, two profiles, all six bijections and all three swaps. The larger grid covers 12 seeded stream sets, eight seeded keys and all 253 swaps; no big-alphabet search or global optimum is evaluated there.

All 1,644 small searches reproduce independent exhaustive full-score best-step choices, keys, ratios, trajectories, final scores and convergence. Every accepted step improves strictly, no key repeats, and all endpoints are local optima. Every endpoint also reaches the globally best score among the six toy keys: zero global failures in this fixed grid. In 996 query/start records, the objective has multiple globally maximizing keys. These repeated records are dependent, not 996 independent statistical observations or true-key failures. The full maximizing-key lists are retained.

All 14 scientific fixtures pass: empty/one-letter alphabets, stream boundaries, absent-symbol invariance, pair overlap without double counting, invalid counts/keys/weights, exact swap ratios, strict ascent, ties and cap behavior. The independent audit imports no production key kernel; it scores translated literal streams and enumerates full keys. Both storage guards finish with zero events. No corpus/native/CAL/FINAL/SeedLing text, GPU, Azure/reset/publication/contact.

## Next step and limits

E216's known-key source recovery audit is still running. If that mechanism qualifies, separately register a fixed-budget random-hidden-key benchmark. Explicitly supply the assumed cipher family and any known segmentation or abstract pair structure. Report observed-letter key accuracy, exact plaintext recovery, wrong high-score keys, incomplete searches and unused-letter ambiguity. Do not tune on exposed CAL sources or infer a native language from a plausible score.

Toy convergence is not evidence that a 23-letter source key is recoverable, and even a recovered artificial key would not establish Voynich's historical mechanism.

## Plain-language explanation

**Question.** Can we correctly calculate whether exchanging two proposed letter assignments makes a reading score better?

**Approach.** We checked every exchange against a complete recalculation, then checked small searches against every possible key.

**Findings.** The calculations agree exactly. The small searches find the best toy score, but many toy scores allow more than one key.

**Limits.** These are generated mathematics checks. They do not show that we can recover an unknown key on real text or read Voynich.

**Next step.** Hide random keys in known source messages and test recovery under fixed rules, after the current supplied-key mechanism audit finishes.

[Protocol](../experiments/E217_exact_bigram_key_kernel_protocol_v1.md), full diagnostics, [audit](../results/E217/v1/validation.json).
