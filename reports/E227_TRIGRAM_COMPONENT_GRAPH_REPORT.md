# E227 — Richer context without discarding character-grouping alternatives

2026-10-04. Six mathematical gates **{'all_short_literal_oracles': True, 'order2_E215_exact': True, 'history_components_and_barriers': True, 'path_and_aggregated_stream_distinction': True, 'long_numeric_mass_exact': True, 'invalid_empty_boundary_fixtures': True}**; joint **True**. Source-free qualification only.

## Question and method

Opaque-label E218–226 key searches receive already separated cipher components. A manuscript decoder must retain competing groupings. The new backward graph adds two-letter plaintext history to the E215 component/separator edges: first letter uses start score, second a pair score, later letters a triple score. History crosses observed spaces and component boundaries; empty token barriers do not reset it. The two-letter history state is distinct from choosing a single plaintext prefix.

Exact backward dynamic programming returns positive path count,total path mass,best single-path score/count and lexical extremes among best paths. A separate target-constrained forward calculation sums every path producing the selected literal string. A maximum path can belong to a less probable combined string: the explicit fixture has bestpath b weight3/2, while two aa paths sum2. We do not call the maximum path the aggregated-plaintext mode or claim posterior semantics.

The literal two-letter alphabet/ambiguous catalog is artificial. Three complete positive score profiles,323queries,two orders and r0/3%/100% plus disabled channels are fixed before execution. Triple weights in nonuniform profiles are arbitrary exact positive weights, not normalized conditional probabilities. Channel q17/36 uses final unary forcedweight1 and hidden/observed separator factors; finite-deck/code-choice/rejection likelihood is absent.

## Verification and results

All **43fixtures** pass. Independent complete literal component enumeration and full-character rescoring match all fields for **7,752short cases** encompassing **103,524positive paths**. All **3,876order2** cases reproduce sealed E215 exactly except descriptive scope; **1,292uniform order3** cases also match. Neither production graph nor its edges is imported by the oracle.

For **12long cases** (100/500 repeated glyphs,threeprofiles,twoorders), independent forward catalog recurrences match count,totalmass,bestscore,bestpathcount. Independently target-restricted recurrences verify selectedmass and existence of a globally best path producing the chosen string. Uniform counts/masses also match E215 exact recurrences. Full independent lexical-extreme verification on long weighted cases remains explicitly **unqualified**: differently sized emitted prefixes can reverse lexical order after extension. Short exhaustive lexical checks and backward logic do not erase this stated audit limit.

Guarded primary **14.55s**, audit **39.00s**, no new physical storage events; prior sealed hashes exact. E211/E215 unchanged. No language corpus/manuscript/CAL/FINAL/source downloads/GPU/Azure/reset/publication/contact.

## Next step

Register a known-key complete-cipher benchmark with ambiguous components and missing spaces, using previously frozen language scores and source outputs. Compare richer context with the exact old baseline and wrong-language controls. Recovery success and language selectivity are separate empirical gates; mathematical qualification alone does not supply a historical key, cipher or translation.

## Plain-language explanation

**Question.** Can we consider several ways of grouping unfamiliar marks while using more neighboring letters to judge possible readings?

**Approach.** We built a calculator that keeps the alternatives, then checked thousands of tiny examples against an exhaustive list of every possible reading.

**Findings.** All7,752small examples match exactly, and the large examples pass independent numerical checks. The earlier simpler calculator is reproduced exactly when the extra context is turned off.

**Limitations.** This proves the calculator works for its stated rules. It does not prove those rules fit Voynich, and the most likely single path can differ from the most likely text after combining paths. A specific large-case alphabetical audit remains incomplete.

**Next step.** Test the calculator on encrypted practice passages whose original text we know, before interpreting manuscript text.

[Protocol](../experiments/E227_trigram_channel_graph_protocol_v1.md), [summary](../results/E227/v1/summary.json), [audit](../results/E227/v1/validation.json).
