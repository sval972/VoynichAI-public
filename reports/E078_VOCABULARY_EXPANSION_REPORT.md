# E078 - A larger dictionary improves recovery but does not validate readings

Completed 2026-09-24. Fixed keys, newly reserved control passages; no native manuscript analysis.

## Plain-language explanation

We doubled the fitting text used to build the dictionary, from 10,000 to 20,000 words in each language. We kept the same letter keys and tested on a fresh 2,000-word passage per language.

More vocabulary helped all four decoders recover more correct words. Arabic improved from 1,185 to 1,398 correct words; Hebrew from 1,170 to 1,338. But the decoders also made more wrong guesses, because a larger dictionary offers more tempting alternatives. Arabic's supposedly unambiguous wrong answers rose from 25 to 28. A bigger dictionary therefore improves coverage without making a matching word proof of a correct reading.

The next step is to use neighboring words to choose among anagrams, then deliberately scramble word order to test whether that context actually helps. These remain artificial ciphers in known languages. We have not read any Voynich passage.

## Frozen comparison

The [protocol](../experiments/E078_vocabulary_expansion_protocol_v1.md) fixes old GEN/EXO positions0:5000 per book and expanded positions0:10000. E055 normalization and E076 cipher alphabets are unchanged. Dictionary counts and fitting IDs were frozen before opening NUM/DEU positions7000:8000. All query IDs are separate from fitting and earlier selected intervals. The E076 U primary keys and E077 U tied-key pools are unchanged; no optimization or policy selection occurred.

Distinct vocabulary grew Arabic3,211 to5,629; English1,112 to1,705; Hebrew2,938 to5,114; Latin2,554 to4,470. Every fitting word fits the frozen alphabet; the protocol would have preserved and separately reported inaccessible words rather than silently deleting them.

## Results on the common fresh interval

Every count below is out of2,000 target words. Singleton requires every key in the finite tied pool to offer exactly one identical word. Primary uses the fixed selected key and fitting-frequency choice.

| Supplied view | Target dictionary coverage, old -> expanded | Primary correct | Primary wrong | Singleton wrong |
|---|---:|---:|---:|---:|
| AR_LETTERS | 1227 -> 1458 | 1185 -> 1398 | 82 -> 94 | 25 -> 28 |
| EN_LETTERS | 1637 -> 1762 | 1617 -> 1717 | 31 -> 32 | 16 -> 2 |
| HE_FINAL | 1291 -> 1496 | 1170 -> 1338 | 231 -> 264 | 79 -> 67 |
| LA_EXPANDED | 1339 -> 1524 | 1303 -> 1485 | 48 -> 52 | 11 -> 12 |

Expanded singleton outputs were Arabic1,282 with1,254 correct; English1,558 with1,556 correct; Hebrew904 with837 correct; Latin1,254 with1,242 correct. All remaining singleton mistakes again have targets absent from the fitting vocabulary. These are observed outcomes, not calibrated confidence levels.

The dictionary's target coverage rises monotonically because it is nested. Prediction accuracy and the number of mistakes need not be monotone: fitting frequencies change and new candidates compete with old ones. Here primary correct counts and wrong counts both rise in every view because the decoder abstains less. Singleton wrong counts decrease in English/Hebrew but increase in Arabic/Latin. Full correct/wrong/abstained transitions are retained in transitions.json, not summarized as one success rate.

All policies and oracle diagnostics retain true-key frequency and singleton outputs separately. The true key was used only to encrypt the known controls and audit recovery, never to select the search keys. Target coverage is a candidate ceiling, not an attained translation score.

## Interpretation and limitations

Observation: additional fitting vocabulary improves selected-key word recovery on these reserved passages. Inference: missing vocabulary accounts for a substantial part of the previous decoder deficit. It remains insufficient to resolve anagram ambiguity and false matches. No guarantee of monotone accuracy, robust rejection or applicability to medieval spelling follows from this one fixed comparison.

Source languages and alphabets were supplied, texts are related modern Bible editions, and keys are artificial bijections. The fresh interval makes this a prospective check of the fixed vocabulary change within this control family; it is not independent evidence for any Voynich language. Further dictionary-size tuning is not the next priority. [E079 design](../experiments/E079_design_brief.md) instead isolates contextual information under frozen rules.

## Verification

[Independent validation](../results/E078/v1/validation.json):10 tests;88,000 source token IDs reconstructed;48,000 independent count-vector candidate checks;16,000 prediction rows;40 summaries;160 block summaries;20 complete transition tables. All3,200 earlier sealed hashes pass. Old fitting counts reconstruct E071 exactly, and new fitting/query IDs and freeze timing pass. No native holdout, GPU or Azure use.
