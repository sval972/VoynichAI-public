_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E598 — Alternative source decompositions are handled as genuine choices

14 October 2026. Source-free qualification; registration and input freeze precede search, output freeze precedes exhaustive independent audit.

## Plain-language explanation

**Question.** A manuscript word can be split into formal transcription symbols in several ways. Can the search allow any valid split without wrongly demanding that every split work?

**Approach.** We built a search that keeps these splits as alternatives. We tested 279,885 small questions for which every complete rule can be listed, including examples where alternative sets overlap or different letter sequences produce the same symbols. A separate auditor checked the search against every complete rule.

**Finding.** All 279,885 answers agree: 149,948 possible and 129,937 impossible, with no unknown or unfinished questions. Every possible answer's saved partial rule guarantees exactly the number of full rule completions it claims. The search took about40seconds and the exhaustive audit about53seconds.

**Significance.** We can now add more training words without choosing a convenient split or creating a false contradiction by requiring all their splits simultaneously. This removes a specific source of error in the next manuscript experiment.

**Limits.** These are deliberately constructed correctness tests, not new manuscript readings. The model still assumes one shared injective letter-to-symbol rule with bounded nonempty values, dictionary words and positive constraints. It does not require unambiguous reading, prove unique messages or identify a language.

**Next step.** Select additional training word types independently of candidate fit, preserve every available source route and its uncertainty, and test the existing conditional candidates and source cases against those words. Keep finite-dictionary tests separate from a whole-book explanation.

## Matrix and exactness

Raw binary universe0,1,00,01,10,11. All63nonempty option sets are tested singly and all2016unordered pairs with replacement are tested as two observation groups. Four literal word inventories cover basic distinct units, unused words, repeated units and restricted dictionaries. Every model preserves a three-unit inventory, including unused units. There are8316binary models and380PUA models, the latter retaining an additional unobserved original atom. Binary code domain6 has120full injective three-unit keys; three-atom domain12 has1320.

Each model has a base query, every existing word/raw query and eight deterministic joint queries, including same-word constraints that test output functionality. Overlapping observation groups need not represent distinct outputs; only distinct singleton raws support the simple cardinality shortcut. Distinct word sequences may produce aliases even with injective letter values. All unused dictionary entries remain available.

| Outcome | Questions |
|---|---:|
| Possible | 149,948 |
| Impossible | 129,937 |
| Resource unknown | 0 |
| Not run | 0 |
| Total | 279,885 |

Every positive record contains fully bound option/word witnesses for each observation, plus shared positive queries. Unassigned letter units can take every remaining distinct common-domain value; the exact certificate count is P(D−s,M−s). Every such completion is explicitly checked in the finite audit. No full message or UD count is inferred from it.

The [exactness note](../research/notes/E598_OPTION_SEARCH_EXACTNESS.md) explains branch coverage, repeated-unit binding, injection, memoization, resource censorship and the positive-disjunction alphabet-capacity extension. This extension retains atoms from every alternative; it does not turn alternatives into required observations. Global UD, per-unit value restrictions, negative reading constraints and probabilities are excluded from that proof.

## Verification and retention

Twelve scientific fixtures pass. The independent auditor reconstructs all8696models and every query, imports no search/reduction helper, enumerates120/1320complete keys per mode, verifies every completed answer and all149,948positive certificates, and preserves actual original-domain capacities. P1–P5 pass. No cap increase, outcome-selected subset, false negative, UNKNOWN or failure occurred.


Artifacts: [registered protocol](../experiments/E598_ALTERNATIVE_OBSERVATION_QUALIFICATION_PROTOCOL.md), models, queries, [summary](../results/E598/v1/summary.json), full-key audit. E594 and all earlier engines/outcomes remain unchanged. This establishes a computation method, not a decipherment or an established cipher family.
