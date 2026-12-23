# E267 — Multiple historical expansions improve coverage; position improves prediction

2026-10-04. All three descriptive predictions and independent scientific checks **PASS**. On the preserved Old Norse historical control, a multi-expansion channel can produce 99.403% of changed held-page words. A one-expansion-per-sign comparison cannot produce 41.913% of them. A fixed START/INNER probability mixture improves common-support prediction. **The entire editorial expansion is supplied to every model. This is conditional writing-channel prediction, not decoding unknown text.**

## Frozen question and data

E265's restricted deterministic two-alias framework selected no historical families. E267 instead retains all training-derived nonempty marked expansion/surface pairs, including composite signs, ambiguous readings and overlaps. The unchanged E013 archive contains 63,226 records; 59,158 qualify under the original accepted/nonempty/page-present policy, including 21,275 changed and 37,883 unchanged words on 123 page-event identifiers. All 4,068 original exclusions remain accounted for. These events are not independent manuscripts or newly verified physical folios.

Five fixed SHA-256 page-event folds keep each target page out of its fit. Source words, exact Unicode/case/combining/private-use characters, editorial spans, outside chunks and references are unchanged. Training inventory never receives a held-page target span. The source was globally inventoried in earlier work, repeated words cross pages, and related page events share one edition. This remains developmental cross-page prediction, not a fresh independent historical corpus.

## Proper conditional channel

Given a complete canonical word, each position allows its literal current codepoint and every training marked expansion matching that canonical prefix. Every action consumes and emits nonempty strings. Counts plus 1/2 are normalized over available actions. Since all branches advance within a finite supplied word and a literal path always exists, the conditional distribution over complete surfaces sums to one. Dynamic programming sums all action paths producing the observed surface.

FULL retains all training expansion pairs. MODE keeps one expansion per exact surface sign by training frequency, then exact lexicographic tie breaking; its restricted table is a control, not an adopted reading. FULL_POSITION uses FULL's inventory and averages separately normalized pooled and START/INNER action probabilities equally. No additional context, word identity, page, terminal or neighboring-word feature was searched after outcomes.

## Coverage and the cost of ambiguity

| Variant | Supported all words | Unsupported all words | Supported changed words | Changed coverage |
|---|---:|---:|---:|---:|
| FULL | 59031 | 127 | 21148 / 21275 | 99.403% |
| MODE | 50241 | 8917 | 12358 / 21275 | 58.087% |
| FULL_POSITION | 59031 | 127 | 21148 / 21275 | 99.403% |

All unsupported FULL words are changed. The 127 unsupported records remain in the complete predictions; no replacement spelling or target-derived alias was added. FULL_POSITION has identical support to FULL. MODE's 8,917 changed failures versus FULL's 127 make fixed expansion inadequate for this selected control.

**Every variant has zero-probability observed words, hence infinite full-set mean log loss.** Finite means below refer only to the explicitly stated common-support subsets, never to all 59,158 words. Lower bits indicate better conditional surface prediction.

| Comparison | Subset | Variant | Words | Page events | Mean bits/word | Equal-page mean |
|---|---|---|---:|---:|---:|---:|
| FULL_vs_MODE | ALL | FULL | 50241 | 123 | 0.896417 | 0.895275 |
| FULL_vs_MODE | ALL | MODE | 50241 | 123 | 0.818908 | 0.817101 |
| FULL_vs_MODE | CHANGED | FULL | 12358 | 123 | 3.088261 | 3.100272 |
| FULL_vs_MODE | CHANGED | MODE | 12358 | 123 | 3.022872 | 3.034002 |
| FULL_vs_FULL_POSITION | ALL | FULL | 59031 | 123 | 1.476247 | 1.461871 |
| FULL_vs_FULL_POSITION | ALL | FULL_POSITION | 59031 | 123 | 1.356569 | 1.343246 |
| FULL_vs_FULL_POSITION | CHANGED | FULL | 21148 | 123 | 3.795733 | 3.774948 |
| FULL_vs_FULL_POSITION | CHANGED | FULL_POSITION | 21148 | 123 | 3.489897 | 3.467778 |

FULL_POSITION improves both token and equal-page means on all common-support words and changed common-support words, satisfying the registered third prediction. MODE predicts slightly better on the subset it can already produce; restricting alternatives can reduce their probability cost while discarding many genuine forms. This explains why broader coverage and lower common-support loss must both be reported rather than collapsed into one favorable score.

The 99.403% figure is **support**, not 99.403% correct reading or translation. Every complete canonical word was given to the model, including its length. The experiment does not identify the manuscript's natural language; Old Norse is the supplied source identity.

## Independent verification and operations

All 32 fixtures pass. Independent finite action-path enumeration checks 381 canonical/model cases and 152,821 distinct surface probabilities, each with total conditional mass exactly one. A different memoized backward recursion independently reproduces all 177,474 held-page probability Fractions. Source reconstruction, 231,092 original events, all 63,226 decisions/references, SHA folds, all 15 fitted count tables, MODE choices, coverage, page metrics and predictions agree exactly. Prior seals and source hashes pass.

Primary 90.75 seconds; independent audit 68.17 seconds. Both actual-base guards report no physical events. No new source, native/protected split, GPU, Azure resource, reset, contact or publication.

## Decision and next step

The broader conditional framework is usable for a qualified historical control, while zero-support exceptions remain unresolved. Next register a bounded inverse-reading pilot using only training-page canonical vocabulary and a proper finite word prior. Sum P(word) × P(surface|word) over candidate words without giving the held target expansion or length. Compare word-frequency and uniform priors, account for words absent from training, retain posterior ambiguity and stress the model with perturbed or guaranteed unsupported input. This is a learned known-mechanism/source control, not an unknown Voynich key. Do not use these results to adopt f/p expansions in native text.

## Plain-language explanation

**Question.** Can a model handle the fact that one medieval abbreviation mark can stand for several spellings?

**Approach.** We fitted rules on some pages and checked other pages. We told the models each editor-expanded word, then asked how likely its original abbreviated spelling was. One comparison allowed only one expansion per mark; the others retained several.

**Findings.** Keeping several readings covered almost all abbreviated examples. Restricting each mark to one reading lost about 42% of them. Knowing whether a choice happens at the beginning or inside a word also improved prediction.

**Limitations.** We supplied the expanded answers. Some spellings still received no probability, and the data come from one already studied edition. This does not read Voynich.

**Next step.** Hide the held-page expanded answers and see whether a training-only vocabulary can recover them while honestly recording unknown words and ambiguous readings.
