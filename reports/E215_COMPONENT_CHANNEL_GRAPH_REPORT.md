# E215 — Component and separator-loss score qualification

2026-10-04. All six registered mathematical gates pass. No corpus or decipherment experiment yet.

## Model and exact scope

A new graph retains every literal codebook component emitting one or two letters. One-letter components carry17/36, two-letter components19/36, with the actual forced final single-letter rule represented by factor1. Each hidden component boundary inside a visible token carries the supplied separator-loss rate r; each observed separator carries1-r. No hard two-component limit is imposed. Character start/transition odds remain explicit, positive exact rational inputs.

At r=0 an internal split is impossible; each visible token must be one ordinary component. At r=1 an observed separator is impossible. Zero factors remove paths exactly; no epsilon or underflow substitution. Empty input retains one empty path/unit mass. A structurally matchable graph can nevertheless have no positive paths under a boundary condition. Counts therefore mean positive-score paths.

Backward dynamic programming returns all-path mass, maximum-path score/count/lexical extrema and the exact combined mass of the selected stream. Maximum-path selection remains different from maximum combined-stream selection. Disabled channel factors reproduce the previously qualified E211 graph on compatible books.

This is an ideal component/spacing score, not the full original cipher likelihood. Finite-card decks, conditional code choices, rejection sampling and actual seed ensembles remain omitted. Comparing unknown plaintext lengths with character odds may still cause a scoring bias. Mathematical correctness does not establish reliable source recovery, semantic confidence, an unknown key or native translation.

## Registered checks

All2,907 generated cases agree field-for-field with an independent exhaustive oracle: three fixed character profiles, three rates and323literal token queries. The oracle directly matches literal codebook substrings, forms complete component lists, applies global missing/observed boundary counts and scores whole plaintext paths without using production graph edges or recurrences. It checks30,951positive paths.

All969disabled cases exactly reproduce sealed E211 outputs except the explanatory scope label. r0single-component, r1observed-separator impossibility and positive-rate retention of every valid alternative all pass. Two100/500glyph long cases agree with independent exact total-mass and count recurrences; counts exceed64bits. Their full best-selection fields remain preserved but are not claimed independently verified by those two long recurrences.

All20scientific fixtures pass, covering empty/unknown/zero factors, forced final-single, internal and observed boundary factors, context across separators, multiple components, invalid inputs and exact ties. Both storage guards finish successfully with zero events. No source corpus, native/CAL/FINAL, model fitting, GPU, Azure/reset/publication/contact.

## Next step

Register a prospective adaptive FIT comparison using the already frozen E212ciphertexts/targets and identical four context arms. Predict that preserved-space originalv2messages recover exactly across all arms, and test .03 recovery without tuning weights. Preserve originalv1ambiguity and every E212failure. Even perfect recovery with a supplied artificial key would qualify a mechanism, not identify Voynich's actual language or key.

## Plain-language explanation

**Question.** Can we correctly represent how the cipher makes words and occasionally removes spaces?

**Approach.** We built a separate model of these rules and compared it with every possible reading of thousands of small examples.

**Findings.** The model agrees exactly with exhaustive calculations. With no removed spaces, it allows one cipher component per word; when spaces can disappear, it keeps longer combinations as possibilities.

**Limits.** This verifies our calculations, not the manuscript. Some original cipher rules are still absent, and we have not yet tested recovery on the known source messages.

**Next step.** Test those frozen messages using the supplied key, preserving all successes and failures.

[Protocol](../experiments/E215_component_channel_graph_protocol_v1.md), [complete qualification](../results/E215/v1/summary.json), [audit](../results/E215/v1/validation.json).
