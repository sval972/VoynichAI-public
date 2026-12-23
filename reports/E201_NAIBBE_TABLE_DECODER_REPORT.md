_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E201 — Exhaustive Naibbe table and ordinary-token decoder controls

2026-10-04. Adaptive known-key mechanism qualification; no manuscript or language-corpus inputs.

## Result

The published original v1 and stricter v2 have different recovery guarantees. The original admits ambiguous ordinary tokens; v2's accepted canonical tokens all decode correctly in isolation. Every canonical plaintext pair has at least26 safe table choices. This supports a separately controlled v2 ordinary-token branch, while the combined six-predicate necessary qualification fails because the original-version uniqueness and exact-decoding predicates fail. No whole-message, erased-spacing or original-spelling guarantee follows.

The raw table has414 rows, all canonical23 letters in all three states/six tables. The54 missing prototype keys are exactly j/k/w across states/tables; they are not silently repaired. Source cleaning maps these ASCII letters into the canonical domain, but can retain other unsupported Unicode letters. Full26 diagnostics deliberately retain placeholder fallback strings.

| Domain | Unigram choices | Mapped unigrams | Exact unigram decodes | Bigram choices | Mapped bigrams | Unigram collisions | Multiple plaintexts | Raw-pair collisions | v1 accepted | v1 exact | v2 safe | v2 exact |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| canonical23 | 138 | 138 | 138 | 19044 | 19044 | 131 | 333 | 214 | 18913 | 18711 | 18711 | 18711 |
| prototype26 | 156 | 138 | 138 | 24336 | 19044 | 131 | 333 | 214 | 24205 | 18711 | 24003 | 18711 |

Counts describe exhaustively enumerated code choices, not probabilities under shuffled decks. Some collision categories overlap. The original canonical version permits18,913 choices;202 have different plaintext alternatives and return ambiguity expressions rather than a unique correct answer. For example, `doly` can read `bt` or `md`, `dols` can read `br` or `mq`, and `ody` can read `di` or `tt`. Every counterexample is retained in the full summary, not just these illustrations. V2 excludes the ambiguous choices and has18,711 accepted canonical choices, all exactly recovered. All529 ordered pairs remain available. No different-letter reverse-map overwrites occur in any of the three actual table states; the source's last-assignment policy is therefore a potential limitation that does not produce this table's failures.

| Registered canonical predicate | Result |
|---|---|
| active_mapping_complete | PASS |
| active_unigram_unique_and_recovered | PASS |
| v1_allowed_unique_plaintext | FAIL |
| v2_safe_choice_every_pair | PASS |
| decoder_v1_exact | FAIL |
| decoder_v2_exact | PASS |

Joint necessary qualification: **FAIL**. The failed original-version predicates are preserved; they do not negate the separately recorded v2 successes. A finite retry fallback still has no unconditional guarantee of selecting a safe choice in a stochastic stream. Exact ordinary tokens also do not settle loss of ciphertext separators or original plaintext word boundaries.

## Verification and source execution limits

Twenty-two source-free scientific fixtures pass before table analysis. Independent DictReader/cartesian reconstruction and a character-trie inverse parser verify all156 unigram choices/24,336 bigram choices,529 canonical pair summaries,48,984 original-decoder calls,36 cleaner controls, all counterexamples and six predicates exactly. The original selected v2 catalog matches the independently enumerated full26 catalog;468 prototype constructor entries match. Both card decks permit every table pair, without assuming realized draws are uniformly independent.

Only whitelisted source function ASTs executed through a disclosed dictionary-row interface adapter. No pandas import, repository main/top-level/file I/O, stochastic encoder, corpus, manuscript or reserved-source content executed. Original source/license/citation headers remain preserved; attribution is Michael A. Greshko(2025), DOI10.1080/01611194.2025.2566408. Shared original function bodies and the interface adapter do not constitute an independent pandas/full-program replication. The verifier independently reconstructs decoding policy and inverse sets.


## Plain-language explanation

**Question.** Can the published cipher recover every permitted small piece of text using its own tables and decoder?

**Approach.** We checked every one-letter table entry and every possible pair of two-letter table choices. We kept every alternative reading and independently repeated the checks.

**Findings.** The original version allows some outputs with two different answers. The stricter version removes those outputs and still offers many valid ways to encode every supported two-letter input. Its accepted individual tokens decode correctly.

**Limits.** This does not show that the manuscript uses Naibbe. It also does not show that an entire encrypted message remains readable after the program removes spaces, or that original spelling and word boundaries can be restored. The artificial system has a known key; the manuscript does not.

**Next step.** Register a controlled test of joined ciphertext tokens and whole-message recovery, retaining ambiguity and failure. Qualify that mechanism before any fixed-key, TRAIN-only manuscript compatibility study; statistical resemblance alone cannot establish a decipherment.

[Protocol](../experiments/E201_naibbe_table_protocol_v1.md), complete results and counterexamples, [independent validation](../results/E201/v1/validation.json), [source review](LR007_NAIBBE_SOURCE_REVIEW.md).
