# E221 — Richer context fixes the observed objective failures

2026-10-04. Registered diagnostic gates: **{'mathematical_and_source_exact': True, 'truth_above_every_wrong_natural_endpoint': True, 'fewer_natural_messages_with_wrong_above_truth': True}**. Joint diagnostic gate: **True**. This experiment performs no key search.

## Question and frozen method

E218 recovered no complete messages with unknown random keys. Five natural matching-language guesses scored below their correct keys, while three wrong guesses scored above the correct keys. Those are different problems: missed opportunities in the search and mistakes in the objective.

E221 trains a fixed Laplace-one character-trigram model on exactly the same previously exposed E212 context-fit prefixes: 100,000 canonical characters per Latin/English language, same groups, source order, normalization and paragraph boundaries. The first-character and first-pair factors remain the old smoothed weights. No interpolation or outcome-selected coefficient is added. The per-position multiplier 23 is constant across these length-120 keys and cannot affect their ranking.

For each of the 16 requests, all four old matching-language endpoints, all four old wrong-language endpoints and the audit true key are scored under both languages and both orders. All origins and duplicate full keys remain. Distinct observed-symbol assignments are also reported, because unused symbols can have indistinguishable completions. Inserting the true key is a diagnostic intervention, not solver recovery.

## Results

Under matching trigram context, the true key strictly exceeds **every wrong saved endpoint in all eight natural messages**. The matching bigram score does so for five; it has a wrong endpoint above truth in three. That number falls from **3/8 to 0/8** for this frozen candidate collection. Both Latin and English separately have 4/4 passing trigram comparisons. All scientific diagnostic gates pass.

| Source | Kind | Model arm | Order | Truth above all wrong endpoints | Messages with wrong above truth | Wrong comparisons above truth | Correct characters of chosen saved endpoint |
|---|---|---|---:|---:|---:|---:|---:|
| LA | natural | MATCHING | 2 | 3/4 | 1/4 | 1 | 143/480 |
| LA | natural | MATCHING | 3 | 4/4 | 0/4 | 0 | 175/480 |
| LA | natural | OTHER_LANGUAGE | 2 | 0/4 | 4/4 | 23 | 99/480 |
| LA | natural | OTHER_LANGUAGE | 3 | 2/4 | 2/4 | 5 | 82/480 |
| LA | shuffled | MATCHING | 2 | 0/4 | 4/4 | 29 | 62/480 |
| LA | shuffled | MATCHING | 3 | 0/4 | 4/4 | 30 | 69/480 |
| LA | shuffled | OTHER_LANGUAGE | 2 | 0/4 | 4/4 | 32 | 9/480 |
| LA | shuffled | OTHER_LANGUAGE | 3 | 0/4 | 4/4 | 29 | 14/480 |
| EN | natural | MATCHING | 2 | 2/4 | 2/4 | 3 | 256/480 |
| EN | natural | MATCHING | 3 | 4/4 | 0/4 | 0 | 275/480 |
| EN | natural | OTHER_LANGUAGE | 2 | 0/4 | 4/4 | 21 | 53/480 |
| EN | natural | OTHER_LANGUAGE | 3 | 1/4 | 3/4 | 5 | 130/480 |
| EN | shuffled | MATCHING | 2 | 0/4 | 4/4 | 27 | 64/480 |
| EN | shuffled | MATCHING | 3 | 0/4 | 4/4 | 28 | 53/480 |
| EN | shuffled | OTHER_LANGUAGE | 2 | 0/4 | 4/4 | 30 | 37/480 |
| EN | shuffled | OTHER_LANGUAGE | 3 | 0/4 | 4/4 | 24 | 24/480 |

The final column chooses among the eight old endpoints only, excluding the injected true key. No saved endpoint becomes an exact message merely by rescoring. These are fixed-candidate agreement counts, not a new solver's accuracy. Shuffled controls retain high-scoring wrong assignments; their source order has deliberately been destroyed. Wrong-language controls remain separate. Neither control establishes a native language classifier.

## Independent verification and limitations

All **576** exact scores agree with independent literal position scoring. All **128** old endpoint scores reproduce E218 exactly. The verifier independently reconstructs eligible spans, canonical normalization, context prefixes, complete counts, smoothing weights, candidate origins, ranks and metrics. It imports neither the new model helper nor production key kernel. All **32** scientific fixtures pass. Both guarded phases finish without storage events. Source hashes, exposure, duplicate/tie diagnostics, failed alternatives and all controls are retained.

The correct keys were already available in an audit ledger. The true key may still lose to untested wrong keys, and the richer score can create additional local optima: E220's tiny generated trigram grid already contains local/global gaps. These reused FIT examples are not fresh heldout sources. Character normalization discards original spelling distinctions and word spaces. The supplied cipher family, token component structure and source language make this much easier than Voynich. No native key, mechanism or reading follows.

## Next step

Register E222 with the same request-only interface, four starts, strict search rule and fixed budget, changing only the qualified trigram objective. The solver must never read the true-key ledger. Compare exact message recovery, aligned character agreement, wrong-language/shuffled controls, convergence, and truth-versus-selected score after the search. Preserve the E218 failure unchanged.

## Plain-language explanation

**Question.** Does looking at three consecutive characters help the score recognize the correct letter assignments?

**Approach.** We compared the correct assignments with every wrong assignment saved by the earlier search, using the same permitted training text.

**Findings.** The richer score prefers the correct assignments in all eight natural examples. The older score preferred a wrong assignment in three.

**Limitations.** We gave this comparison the correct answer. A search still has to find that answer without being shown it, and other wrong answers might score even higher.

**Next step.** Run that search under fixed rules, with the correct answers kept out of its input. This is progress on controlled examples, not a Voynich translation.

[Protocol](../experiments/E221_fixed_candidate_trigram_diagnostic_protocol_v1.md), all strata, [independent audit](../results/E221/v1/validation.json).
