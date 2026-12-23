# E211 — Exact context-weighted reading paths

2026-10-04. Source-free decoder qualification; all six registered necessary predicates pass.

## Question and model

Can context weight alternative variable-length readings while preserving their uncertainty? The qualified decoder matches a literal codebook within ciphertext tokens, preserves remaining spaces as matching barriers and carries plaintext character context across those barriers. Exact positive rational start/transition factors weight each complete parsing.

It retains total weighted mass, path count, best-path score/count, lexical extremes among all best paths, and the combined mass of every path producing its selected stream. Unsupported strings yield no guess; an empty token list has one empty path. It does not normalize manuscript text or assume that a ciphertext word is a plaintext word.

## Verification and findings

Independent direct literal matching enumerated **20,811 complete paths across969 cases**. All stored counts, rational masses, scores, ties, extrema and selected-stream masses agree exactly. All26 scientific fixtures pass. Two100/500-character cases agree with separate integer/Fibonacci recurrences, including counts exceeding64-bit capacity.

A decisive fixture separates two concepts. The highest-scoring individual path emits b, but all paths emitting aa have greater combined weight. The selected b therefore has conditional mass3/7, while aa has4/7. The decoder correctly labels its choice as a maximum path, rather than claiming a most-probable aggregated plaintext. Uniform weights recover structural path counts; a token boundary prevents matching a code across a space.

This qualifies arithmetic and uncertainty accounting. It provides no measured natural-language recovery benefit.

## Limits and next experiment

The normalized mass is conditional on an artificial scoring model over unrestricted parsings. It is not the original finite-card encoder likelihood, a calibrated probability of meaning, or evidence for a historical key. Duplicate paths, changed output lengths and model-dependent preferences remain explicit. Lexical choice among exact ties is a reproducible convention, not linguistic evidence.

Next, register a known-key artificial-message test on permitted natural-source fitting groups. Freeze source-group roles, context counts and decoder settings before reading test outputs; compare correct context, unrelated context and uniform weights. Retain source-version/deck/spacing variants, all candidate uncertainty and wrong/unknown outputs. Unknown-key/native decoding remains separate.

No source corpus, historical image, native heldout or published worked example was consumed. Storage guards report no new events. No Azure, reset, contact or publication.

## Plain-language explanation

**Question.** Can our decoder compare several possible readings without hiding alternatives?

**Approach.** We tested it on artificial examples small enough to list every possible reading, plus two longer examples with exact mathematical answers.

**Findings.** Every calculation matched. We also verified that the best single parsing can differ from the most likely full text because multiple parsings may produce the same text.

**Limits.** This checks the tool, not a manuscript translation. A confident-looking result depends on the assumed model and can still be wrong.

**Next step.** Encrypt known source passages and test whether matching context actually improves recovery, including controls using unrelated context.

[Protocol](../experiments/E211_context_graph_protocol_v1.md), [results](../results/E211/v1/summary.json), [independent qualification](../results/E211/v1/validation.json).
