# E272 — Broader known-system recovery reaches492/500; support and density limits remain

2026-10-04. Scientific audit **PASS**. All500queries complete within the frozen caps, and the registered recovery threshold passes. The all-supported density prediction fails: one original has zero canonical and RAW evidence. Joint descriptive result **FAIL**. No word is removed, no support repaired, and no Voynich reading is claimed.

## Broader sample, unchanged models

Select100original eligible held-page records per E267fold by the frozen full-record-ID SHA rule, without filtering by change, length, vocabulary or predicted support. This gives500words:181changed and319unchanged. None overlaps the old100-case pilot, but the full historical edition and repeated training words were previously studied. This is a new fixed decoding sample in a developmental corpus, **not fresh independent source confirmation**.

Reuse E267's heuristic position channel and E271's opportunity position channel, both canonical source priors and both matched RAW sources. No new fit or feature is introduced. Inference sees only a raw word and the known learned system. Source EOS generates length; the answer and length do not enter decoding. Canonical truth is read after inference.

Each distinct fold/raw observation stores its complete positive canonical vector once, with exact channel probabilities and source priors. There are427distinct observations and16,083canonical vector entries. Case evidence sums all canonical texts and all writing paths, never substituting a best segmentation. Case records and sufficient vectors reproduce every full posterior. All500queries finish; no truncation or resource-censored sample.

## Every original, including failures

Counts include every selected word. Bits below describe only the explicitly finite comparison subset; full-set canonical and RAW losses are infinite for each prior/channel pair because one unchanged word has zero evidence. Finite-subset means cannot replace that failed full-set gate. All page metrics and denominators are retained.

| Channel / source | Stratum | Exact answers | Supported | Finite comparisons | Canonical bits | RAW bits | Wrong ≥99% |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| OLD_POSITION / OPEN_M2 | ALL | 479/500 | 499/500 | 499 | 16.899398 | 15.501797 | 0 |
| OLD_POSITION / OPEN_M2 | CHANGED | 161/181 | 181/181 | 181 | 16.523850 | 12.806845 | 0 |
| OLD_POSITION / OPEN_M2 | UNCHANGED | 318/319 | 318/319 | 318 | 17.113153 | 17.035715 | 0 |
| OLD_POSITION / LEX90_M2_10 | ALL | 491/500 | 499/500 | 499 | 15.258377 | 14.034820 | 0 |
| OLD_POSITION / LEX90_M2_10 | CHANGED | 173/181 | 181/181 | 181 | 15.015919 | 11.647742 | 0 |
| OLD_POSITION / LEX90_M2_10 | UNCHANGED | 318/319 | 318/319 | 318 | 15.396380 | 15.393503 | 0 |
| OPPORTUNITY_POSITION / OPEN_M2 | ALL | 482/500 | 499/500 | 499 | 16.369633 | 15.501797 | 0 |
| OPPORTUNITY_POSITION / OPEN_M2 | CHANGED | 164/181 | 181/181 | 181 | 14.728694 | 12.806845 | 0 |
| OPPORTUNITY_POSITION / OPEN_M2 | UNCHANGED | 318/319 | 318/319 | 318 | 17.303627 | 17.035715 | 0 |
| OPPORTUNITY_POSITION / LEX90_M2_10 | ALL | 492/500 | 499/500 | 499 | 14.712212 | 14.034820 | 0 |
| OPPORTUNITY_POSITION / LEX90_M2_10 | CHANGED | 174/181 | 181/181 | 181 | 13.175546 | 11.647742 | 0 |
| OPPORTUNITY_POSITION / LEX90_M2_10 | UNCHANGED | 318/319 | 318/319 | 318 | 15.586855 | 15.393503 | 0 |

The opportunity mixture recovers492/500(98.4%), including174/181changed(96.13%) and318/319unchanged. The old mixture recovers491/500. OPEN recovery improves479→482. Two true words remain outside the positive candidate sets: one has another supported output, and one has no support. All configurations retain zero incorrect originals at99%word posterior on this sample; that count is **not calibrated confidence** or a guarantee on other cases.

Opportunity prediction improves on changed words but worsens on the finite unchanged stratum. Across499finite comparisons its means improve over the old heuristic, while RAW still predicts better. Full-set support is incomplete, so we retain the registered density failure rather than redefine the gate around favorable common support. This expands E271's scope without erasing E270/E271 failures.

## Scientific correctness and operations

All93fixtures pass:14new scope/aggregation checks plus79sealed channel/source/density tests. The independent audit reconstructs the complete selection, all original references, unchanged source counts against sealed fits, DFS canonical preimages and every old/new rational probability. It verifies32,166channel/candidate checks,15,131canonical/RAW source contexts, all500case records,2,000inverse analyses and2,000RAW comparisons, modes, lengths, truths, strata and predictions. Zero resource-limit cases. Prior seals pass.

Primary 41.66s; audit 72.25s. No physical storage events. No new source, GPU, Azure, protected/native text, account reset, contact or publication.

## Decision and next discriminator

The known-system decoder generalizes beyond the changed-only pilot in this edition. Its strong score depends on supplied Old Norse source identity, annotated training expansions and known actions. Those advantages do not exist yet for Voynich. Preserve missing support and the distinction between answer recovery and complete writing prediction.

Next register an error/ambiguity diagnostic on these unchanged cases. Compare each wrong mode and true answer with training raw/canonical pair counts; distinguish missing actions/alphabet, unobserved productive expansions and genuine observed spelling collisions. Determine whether a word alone can distinguish the alternatives or whether neighboring linguistic context would be needed. This must not silently introduce a word-specific feature grid, rescore favorable cases or claim an oracle as a decoder. Period lexical and physical sign evidence remain independent priorities.

## Plain-language explanation

**Question.** Did our earlier success depend on testing abbreviated words only?

**Approach.** We picked500words by a fixed rule, including ordinary spellings, and reused the same models without supplying their answers.

**Findings.** The best declared model recovered492expanded words. One written word was unsupported, and simpler written-character models still predicted the observed text better on the finite comparisons.

**Limitations.** This is a known historical writing system with annotated examples. It does not give us the unknown Voynich alphabet or meanings. One edition and repeated words also limit generalization.

**Next step.** Inspect what caused the remaining mistakes, especially whether the same spelling can stand for more than one word and require sentence context.
