# E475 — Infer unit-to-string keys from exact known-word cribs

Frozen before corpus outcomes. Extend E468's supplied-key reconstruction with actual inference. This is a controlled capability test, not a Voynich decipherment or an Indic-language probability. Same immutable E468 four metadata-led documents (Sanskrit, Nepali, Hindi, Marathi) and all three stored engineering unit views. No new segmentation or Unicode normalization.

For each of the twelve document/view systems, select the first twelve source-order words whose stored encoded length is at most eight and literal codepoint length at most24. Preserve duplicate words, original indices and exact strings. Selection is an explicit bounded control subset, not representative historical prose. Keys for observed units are kept only in the experiment's truth record; the solver receives opaque integer sequences and aligned literal plaintext cribs.

Model: one nonempty literal substring (length1–16) per opaque unit, injective across units. Repeated units share the same expansion across all selected words. No reordering, sound change, affix edits, skipped units, language model or dictionary. Source words whose true expansion exceeds16 are OUT_OF_MODEL, not language failures.

Three cases per system: correct exact cribs; cribs rotated by one selected word; and correct cribs with the first encountered unit's true expansion explicitly forbidden. Keep all36 cases. Search in source word/unit order and ascending candidate length. Fixed50,000 visited-node/128-solution caps per case; cap reached means CENSORED, never uniqueness or complete absence. Report truth presence among returned solutions separately from search completeness. Wrong or missing-answer cases can produce uniquely fitting but false keys.

P1: ten correctness fixtures, including12 independently exhaustively enumerated toy true-key systems, pass. P2: in every correct uncensored in-model case the actual observed-unit key is present. P3: no true key appears in any missing-expansion case. Recovery fraction, ambiguity, censoring and wrong-crib outcomes are descriptive; no high recovery-rate promise. No corpus or language ranking.

Freeze selected query/truth records, every solution and search statuses before audit. Independent auditor reconstructs exact chosen indices/word pairs, validates every returned key and known truth feasibility, and independently searches each case with a separately implemented iterative stack. It uses the same bounds/order to audit truncation, not an independent natural-text sample. Shared source and conceptual model disclosed.

Short guarded CPU batch, expected <5 minutes, cap300seconds/<10 MB output; checkpoints per system. Notify if sustained machine work becomes necessary. No native/protected data, image views, GPU, network, Azure or model training. Next richer mechanism inference only after these controls clarify what correct cribs can and cannot determine.
