# E010 design brief: dependencies across token boundaries

Created after E009, 2026-09-19. **Draft, not frozen or executed.**

## Plain-language explanation

So far our generators make each token separately, using its supplied length. The next check asks whether neighboring tokens fit together in ways those generators miss—for example, whether the ending of one token is related to the beginning of the next. We will compare the manuscript with the generated material already saved, preserving its line and token-length layout. This could tell us which kind of structure a future model needs, without guessing meanings.

## Bounded diagnostic

Use the unchanged six training views and existing E006 M2P/M2P+LEX and E009 SU/S1P generations, retaining all three seeds. No fitting, regeneration, parameter search or holdout analysis. Measure the association between the last unit of one token and the first unit of the next inside each locus, separately in original EVA codepoints and the checked source-specific canonical STA units. Exclude cross-locus boundaries rather than pretending to know paragraph continuity.

Freeze a within-locus right-edge permutation reference before outcomes. It keeps both edge inventories and line membership, breaks their pairing, and supplies a finite-sample reference for pooled mutual information. Record exactly what line-position and token-length associations it does not preserve. Compare observed-minus-permutation-mean information with the same quantity in each fixed generator, on identical lengths/loci. Keep full pair counts, all randomizations and sample denominators; do not turn a range across three generation seeds into a confidence interval.

This is a diagnostic of a missing dependence, not a causal hand/section test or proof of grammar. The primary units literature reviewed in E008 already discusses edge coupling, so no generic novelty claim is available. If a discrepancy remains across representations, register a narrowly defined cross-token prediction experiment rather than infer a language. Independent images, historical controls and publication novelty review remain unfinished.
