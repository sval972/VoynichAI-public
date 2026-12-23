# LR004 — Word-distribution information: prior art and inference limits

2026-10-03. Scope: one complete general-language preprint, one Voynich abstract. No new manuscript statistics, translation or language identification.

## Sources and consultation scope

Montemurro and Zanette's [version-pinned general preprint](https://arxiv.org/abs/0907.1558v3), dated 27 July 2009, was read as 19 extracted pages. Figures/tables on pages 4, 7, 9, 11 and 13 and equations on pages 6 and 19 were visually checked. The published 2010 version has [DOI 10.1142/S0219525910002530](https://doi.org/10.1142/S0219525910002530); its bytes were not acquired and equivalence is unverified. Extraction can introduce typographical errors, so mathematical transcription was cross-checked with rendered pages.

The paper measures word/segment mutual information beyond a word-position shuffle baseline, preserving total spelling frequencies. It uses equal contiguous blocks, examines 5,258 English books, and relates highly localized words to known themes. Appendix C obtains the expected shuffled entropy from hypergeometric count marginals. Its thematic interpretation rests on known-language examples and a localized-domain model; it does not supply a general semantic identification theorem.

Only the abstract of the authors' [2013 Voynich article](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0066344) was consulted. It interprets organized word distributions and extracted networks as supporting a genuine message. Full native word tables, figures, methods and replication details were not consulted. We retain this as an attributed claim, not an accepted semantic result.

Raw HTTP responses, response headers, timestamps and SHA256 values are preserved in acquisition metadata. The entire 2013 HTML response is cached but the extraction interface retains only its abstract. This distinguishes acquired bytes from content consulted. The review does not open validation/test corpus files or score the native words embedded elsewhere in that page.

## Implications for our experiments

These are project inferences, distinguished from the authors' claims:

| Question | Existing project evidence | Consequence |
|---|---|---|
| Is vocabulary unevenly distributed? | E180 observes small page-cache gains under some weights and representations. | Use a frozen allocation null before interpreting localization. |
| Could broad differences explain clustering? | E178/E181 generated controls show leaf-level mixtures and exact confounding. | Keep within-leaf and broader fold redistribution separate. |
| Does the statistic use adjacent word order? | E179 proves our count-cache complete loss is exchangeable. | Do not describe its findings as syntax, adjacency or historical copying. |
| Does localization establish meaning? | Our generated controls produce localized patterns without meanings. | A structural rejection cannot identify language, cipher or semantics. |
| Is the method new? | Prior distribution/shuffle literature overlaps the underlying question. | No novelty claim; our cache loss and conditional allocation design are distinct statistics, not a replication of the article. |

The upcoming E182 should preserve fixed alpha20, original TRAIN archive slots and literal witnesses. Use within-physical-leaf × supplied-length donor permutations for the primary attribution contrast, with development-fold × length as the broader comparison. Fixed total cache loss avoids the folio-weighting shift that a broader redistribution can create. Preserve the equally weighted historical E180 endpoint as a secondary description. Immobile strata and single-page leaves must remain in the denominators; an uninformative within-leaf result cannot rule out leaf-level localization.

The hypergeometric expectation suggests a possible later source-free qualification of exact average cache loss. That is a prospective implementation idea, not a result or a novelty claim, and requires a separate registration before any native application. E182 can use its already planned finite permutations without that extension. No best scale, cache strength, language or glyph mapping will be selected from CAL or held-out native content.

## Plain-language explanation

**Question.** If a manuscript repeats certain words on certain pages, does that tell us the pages have different subjects?

**Approach.** We reviewed earlier research and compared the idea with our own controlled examples. The next manuscript test will rearrange words under two rules: one keeps them on the same physical leaf, while the other lets them move among more leaves.

**Findings.** Uneven repetition is useful structure to measure, but it can have several explanations. A writer's habits, different sections, or a text-generating process could also concentrate words. Our next test must ask where the concentration occurs before asking what it means.

**Limits.** This review does not translate anything. Our prediction model cannot tell us a word's meaning merely because it repeats. We read the older general-language paper, but only the Voynich paper's abstract, so we have not independently checked its complete Voynich analysis.

**Next step.** Run the registered TRAIN-only allocation comparison, retain all positive and negative outcomes, and judge whether a stronger language or production hypothesis has earned a separate test.
