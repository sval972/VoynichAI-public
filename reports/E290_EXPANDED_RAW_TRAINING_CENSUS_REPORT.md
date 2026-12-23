_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E290: tenfold raw training is affordable but coverage remains sparse

The independent audit PASSes. Three of four registered operational predictions PASS; the100-positive-unit-entry coverage gate FAILs with85/148. The expanded sample preserves the old100-occurrence prefix and all held-page separation, with complete support and no inverse limits. It does not fit or evaluate a decoder. [Protocol](../experiments/E290_expanded_raw_training_census_protocol.md); [validation](../results/E290/v1/validation.json).

## Sample and complete candidate results

Select1,000 fitting occurrences per fold under exactly E278's frozen hash ranking, without abbreviation/answer stratification. Copy the same E280 dictionaries, count-plus-one-half priors, ordinary letter identities, known marker units and consumption bound eight. Aggregate equal raw strings, retaining all counts. The expanded5,000 occurrences yield3,095 raw groups,245,028 original-candidate bindings, maximum12,675 candidates and58,174 visited states per observation. All observations have positive candidate support; no truncation or resource omission occurs. No target queries, occurrence expansion/path answers or annotation correctness enters the census.

Relative to E280's500 occurrences/400 groups/129,788 bindings, occurrence count grows10×, distinct raw groups7.74× and candidate bindings1.89×. This is an execution/coverage finding, not a decoding improvement. E280's original per-observation10,000-candidate gate remains failed; the new total3,000,000-binding resource budget does not revise it.


| Held-page fold | Positive units in100-prefix | Positive units in1,000 sample | Declared unit inventory |
|---|---|---|---|
| 0 | 12 | 17 | 30 |
| 1 | 8 | 18 | 29 |
| 2 | 12 | 18 | 30 |
| 3 | 13 | 17 | 31 |
| 4 | 11 | 15 | 28 |

Positive availability means a raw surface contains the unit as a substring. Composite units may overlap, literal text may contain the same characters, and this is not a counted true marker segmentation or an inferred meaning. Coverage rises from56 to85 fold/unit entries, meeting15 per fold but missing100 overall. Repeated words/pages and overlapping folds are dependent development data.

## Independent audit and operations

The reference reconstructs all5,000 selections directly from source IDs and fitting indices, checks exact old100 prefixes and held-page disjointness, unchanged priors/units and every raw count/coverage entry. It independently scans 36,936,361 dictionary memberships using Boolean suffix recognition, checks all3,095 sorted complete sets and245,028 exact lexical prior bindings, and verifies independent trie prefix counts and all gates. The producer's24 scientific inverse fixtures and4,584 exact independent recognizer checks pass. 33,979 prior unique hashes remain intact.


## What the failure changes

**Observation:** tenfold raw sample growth increases necessary unit availability but leaves63 entries absent. **Inference:** small samples limit possible proposals, while larger sample inference is affordable; this does not show that available units can be assigned correct spellings. Joint operational status remains FAIL because the coverage prediction fails, even though completeness/resource gates pass.

Instead of enlarging or stratifying the sample after seeing its coverage, run one bounded matched extraction on the existing affordable inputs: OLD100 versus EXPANDED1000 under the identical fixed-background, zero-spelling-rule model. Compare top-one proposals and a prospectively defined nested top-three alternative inventory, save/hash all choices before annotation assessment and preserve wrong spellings. This diagnostic proceeds on demonstrated completeness/resources despite the failed coverage target; it does not claim that all operational gates passed. No rate-restart or threshold grid follows. Known source language/dictionary and literal/marker identities, closed-vocabulary omissions and native unknown-source/key limitations remain.

## Plain-language explanation

**Question.** Can we use ten times as many fitting words, and will they show us more abbreviations?

**Approach.** I extended the same predetermined sample from100 to1,000 words per fold, kept the dictionary/model assumptions fixed, and listed every possible original word for each raw string.

**Findings.** The computation is cheap: about12 seconds and333 MiB of RAM. More abbreviation units appear—85 of148 entries across the folds, versus56 before. The candidate list grows by less than twice even though the sample is ten times larger.

**Limitations.** Coverage falls short of our100-entry prediction. Seeing an abbreviation does not tell us its meaning, and this experiment makes no new readings or Voynich translations.

**Next step.** Test whether the additional data produces more correct spelling guesses under the same model, while retaining limited alternative meanings.
