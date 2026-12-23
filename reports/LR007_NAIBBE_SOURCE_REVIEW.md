# LR007 — Published Naibbe implementation: version and decoder audit

2026-10-04. Documentary source qualification; no table collision experiment or manuscript decoding.

## Sources and identity

Michael A. Greshko's 2025 paper, *The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext* (DOI10.1080/01611194.2025.2566408), supplies a relevant mechanism comparator. The [first-party repository](https://github.com/greshko/naibbe-cipher) is preserved at head f2675ec5dd275268bc64dd48ea64fc0e0e9827a2, dated2026-05-29. Seven whitelisted README/license/implementation/table objects are byte-identical to commit d9cab18fafaca29610515753193806652cb019f2 dated2025-09-28. This establishes bounded version continuity; it does not prove the exact files/settings used in the published experiments. Earlier L013 abstract-only and E109 secondary reimplementation evidence remain distinct.

Twelve bounded HTTPS responses are preserved with hashes; seven source Git objects and both trees were independently checked. No input, encrypted, decrypted, notebooks or corpus payloads were acquired. The original500-entry metadata gate failed on544 entries before code acquisition. A recorded amendment increased only that inventory cap to1000. Two later static-check selectors failed on repeated default declarations and quote style; versioned checks preserve both failures and qualify the unchanged sources through syntax structure. These are acquisition/checker failures, not cipher-performance results.

## Mechanisms requiring separate tests

The original encoder rejects a combined prefix/suffix glyph string if it is a listed unigram. This alone does not establish uniqueness among different bigrams. The v2 encoder also checks other raw code-pair choices, and falls back to its last attempted choice after a finite retry budget. The cv/vc reuse version adds respacing and short/long reuse rules. Their defaults and source anchors are separately recorded; the versions must not be pooled as one mechanism.

The cleaner removes accents and punctuation/spacing and performs fixed spelling substitutions, including W to UU, J to I and K to C. Any recoverability claim needs an explicit normalized-text target. Original spelling and word boundaries are not guaranteed by a round trip of this representation. Unicode letters outside the prototype alphabet also need a coverage policy.

The supplied decoder builds reverse dictionaries by assignment, which can discard alternatives if actual table rows share a glyph string. Its BASIC policy prefers a unigram over bigram interpretations. Bigram candidates are split at every possible position and deduplicated; optional compound decoding handles two fragments under a particular dictionary and split policy. These are source observations, not yet measured collision or correctness results. We have not imported or executed the acquired repository code.

The standalone LICENSE contains standard MIT wording; README/source headers also request citation of the paper. Both are preserved and attributed. This documentary review is not a legal interpretation or certification of rights in unacquired corpora.

## Research consequence

Preregister an exhaustive known-key table/control audit before enumerating table outcomes. Distinguish raw code-pair ambiguity from different-plaintext ambiguity, canonical letters from prototype fallback identifiers, and ordinary tokens from space-removed compounds. Check whether every normalized plaintext pair has a safe representation and whether the original decoder actually recovers it. Only qualified controls can support a separately frozen TRAIN-only compatibility question. A deliberately designed cipher matching selected Voynich statistics does not establish historical use, a native key, a language or a translation.

## Plain-language explanation

**Question.** What does this published cipher actually promise, and can its own decoder keep that promise?

**Approach.** We obtained a small, fixed set of files from the author's repository, preserved their exact versions, and read how each encoder and decoder works. We kept the manuscript and reserved language samples closed.

**Findings.** There are several distinct versions, with different ways of avoiding ambiguous outputs. The decoder makes choices that could hide alternatives. We now have exact source files from which to test these questions rather than rely on a description of the cipher.

**Limits.** We have not yet counted ambiguity or tested decoding. Even a successful artificial cipher would be an example of a possible mechanism, not evidence that the manuscript uses it.

**Next step.** Test every table combination and decoder decision on known answers, retain any failures, and use those results to decide whether a carefully controlled manuscript comparison is informative.

[Acquisition contract](../literature/notes/LR007_naibbe_scope_v2.md), source inventory, static audit, validation.
