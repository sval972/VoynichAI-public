_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E522 — Context recognizes ordering but fails the stronger known-key selection test

The frozen small external model trains on 517 segments / 22,955 literal codepoints, with 55 training characters and END/UNK categories. It scores 82 distinct projected candidate readings: 80 wrong dictionary-search keys, the explicitly oracle-supplied actual key, and one oracle-informed wrong alphabet-preserving swap. There are also eleven within-line word-order controls. No key is newly inferred and no Voynich text is decoded.

The preregistered prediction fails: the five-character-context prior does not place the actual key strictly first in both score views. Results for total versus per-event mean natural-log probability:

| Previous-character context | Actual key rank, total | Actual key rank, mean | Actual minus best wrong, total |
|---|---:|---:|---:|
| 0 (unigram) | 1 | 73 | +3.9611 |
| 2 | 1 | 82 | +1.9679 |
| 5 | 7 | 81 | −3.7186 |

The simplest length preference also selects the actual key uniquely: 6,276 predicted events versus 6,277–6,303 for wrong readings. Thus first rank under unigram or order two does not demonstrate added context value. Mean likelihood answers a different question and favors wrong readings here; switching between score views after seeing the answer would be a rescue, not confirmation. The five-character total-score winner is INFERRED_64, a known wrong key. These are one source and heavily related alternatives, not independent successes/failures or a statistical population accuracy estimate.

All eleven word-order controls preserve characters and predicted-event counts. Unigram scores agree within the fixed tolerance. Original word order scores higher than every shuffle/reversal at orders two and five; the five-character advantage ranges from about 165.7 to 288.8 natural-log units. That useful structural signal coexists with failed fine key selection. It does not certify grammar, meaning or answer presence. All candidate readings have two unknown-category occurrences; their literal identities remain preserved.

In both missing-answer subsets, raw argmax still selects only wrong candidates. This is expected because truth is absent by construction. The prior has no calibrated abstention rule, and a score margin does not supply one. The actual key's inclusion in the 82-candidate audit was oracle assistance, not something achieved by the dictionary search or prior.

The independent audit checks all 33,080 model count rows, 93 input identities, 279 aggregate score rows and 14,508 segment scores by separately built event counts and suffix-unwinding arithmetic. Candidate invariants, source spans, ranks and missing-answer controls agree. Nine correctness fixtures pass and both storage guards are clean.


## Plain-language explanation

**Question.** Can the model choose the right reading among wrong ones that are all made of dictionary words?

**Approach.** We trained on other Sanskrit texts, compared eighty wrong readings plus the known correct one and a carefully constructed wrong alternative, and included simple length/frequency checks. We also shuffled word order without changing the words.

**Findings.** The model notices normal word order, but the longest-context model puts six wrong readings ahead of the correct reading. Merely preferring the shortest reading does better in this particular test.

**Limitations.** A text can look language-like and still be decoded incorrectly. The training texts and older control also differ in formatting and subject matter. This is a method test, not a manuscript breakthrough.

**Next step.** Identify which local score changes caused the failure, then test equal-length alternatives so that length cannot supply the answer. Keep a route for rejecting a candidate list that lacks the truth.
