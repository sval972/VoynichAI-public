_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E606 — A qualified optional test for unambiguous formal decoding

## Plain-language explanation

**Question.** Can we ask whether a word-fitting rule also lets a reader recover the letter sequence without conflicting parses?

**Approach.** For rules that replace each letter with one or two formal symbols, we derived a compact exact test for ambiguous decoding. We checked it against two existing methods, then tested the combined dictionary solver against every possible key in small artificial examples. These examples include enough unused symbols to finish a partial rule safely.

**Finding.** All 279,885 symbolic answers agree with exhaustive enumeration. Requiring unambiguous decoding removes 11,812 otherwise possible fits in these artificial cases. The check also confirms that most returned partial rules admit some ambiguous unrestricted extensions: ordinary completion counts must not be presented as counts of readable keys.

**Significance and limits.** This gives us an optional stronger model to test. It does not establish that Voynich used it. Formal symbols are transcription components; unambiguous decoding at that level need not survive their rendering as writing. Context might also resolve an otherwise ambiguous code.

**Next step.** Qualify a faster implementation and separately register manuscript tests on the same original inputs. Keep ordinary feasibility and this stronger condition distinct.

## Registered construction and results

All 8,696 E598 models and 279,885 questions retain their dictionaries, unit inventories, alternatives and positive equations. Each constructed original alphabet was explicitly extended to five atoms, giving a full domain of30 and 24,360 injective three-unit keys. This is a new artificial dataset, not a claim that expansion preserves every old key family. No native text entered E606.

| Measure | Result |
| --- | ---: |
| Possible with formal unique decoding | 138,136 |
| Impossible with formal unique decoding | 141,749 |
| Unknown | 0 |
| Possible without UD on these same inputs | 149,948 |
| Ordinary fits excluded by UD | 11,812 |
| Positive certificates with some non-UD unrestricted extensions | 128,429 |

The literal length-one/two graph criterion agrees with both the qualified remainder test and independent prefix-path product on8,155 codebooks: all4,095 nonempty subsets of the ternary12-value universe and all4,060 three-element subsets of the five-atom30-value universe. Explicit collisions contain two valid distinct complete parses. All22 fixtures pass. The full-key oracle finds23,280 UD keys among24,360 keys per constructed model, before imposing its word observations. These dependent finite questions are correctness checks, not independent research samples or manuscript success rates.

Every positive certificate has a literal full UD extension and an exact explicitly defined fresh-singleton completion family of size P(F,M-s). That is a lower bound on all UD completions. Its ordinary P(D-s,M-s) field counts unrestricted positive extensions and is explicitly labeled accordingly.

## Audit correction and retention

The first independent audit failed because its cache omitted the fresh-atom set when reusing a completion family. Frozen-output diagnosis identifies query24/modelM00002 reusing query12's partial-key family: the appropriate fresh-singleton count changes from12 to6. V2 adds that set to the cache identity. The producer, theorem, inputs, limits and outputs were unchanged; original audit source, failed logs and the diagnostic remain preserved. V2 then passed every registered question and completion family. This is a logical auditor defect, not a storage error.


The new solver is qualified only when the original alphabet contains at least as many wholly unobserved atoms as plaintext units. Models outside that sufficient completion scope are refused as unsupported, never rejected as impossible. Neither the stronger condition nor its failure establishes physical glyphs, language, meanings or a translation.
