# Neighboring words from other leaves did not reliably restore hidden word identities

## Plain-language account

We hid two word names throughout a page and gave the classifiers both possible names. The candidates had the same length and end characters and appeared equally often in each line role. Their complete spellings had occurred on at least two other leaves. We erased neighboring words that were copies or one edit away from either candidate. The remaining clue was which other words stood beside each anonymous word, learned without either face of the assessment leaf.

| Reading | Leaves / questions | Unordered accuracy | Left/right accuracy | Unordered bits over equal odds | Left/right bits over equal odds |
|---|---:|---:|---:|---:|---:|
| ZL | 11 / 50 | 58.8% | 58.6% | −.194 | −.307 |
| IT | 22 / 245 | 51.1% | 49.2% | −.536 | −.877 |
| FSG | 32 / 277 | 49.2% | 49.0% | −.475 | −.714 |

Each leaf has equal weight. IT and FSG supplied enough comparisons. Neither classifier approached the required combination of better probability forecasts and a correct-choice rate above 55%. Both assigned too much confidence to wrong choices. For the left/right model the fixed-score 95% group ranges of bit gain were −1.288 to −.497 in IT and −1.201 to −.314 in FSG. The apparently higher accuracy in ZL comes from 50 questions against a minimum of 150. Its probabilities also scored below equal odds on average.

The probability loss concerns these two specified classifiers. It leaves open whether grammatical classes, other types of context, different writing systems or better calibrated predictions can identify words. The clues in this study were exact neighboring words with all close spellings removed. The two candidate names were supplied; none was translated.

## Verification and next decision

All three invented conditions were correctly distinguished, including one where direction was essential and one with no contextual information. The auditor independently checked the excluded-neighbor sets, the remaining probability mass and both complete assignment weights. All eight source passes closed. Summary SHA256 cf0467eaf246a1edc55faf124db1c17a30fcaff97d0c2ce18e96025a37da536d. Freeze 16ec13e912b31b052bfc4b49149ddb0018cb73d0. Both phase records and leaf checkpoints are preserved. [Frozen study](../experiments/E2274_HIDDEN_WORD_CONTEXT.md)

Next calibrate the task on texts whose words and grammatical categories are documented. Give a classifier either the literal neighboring words or those neighbors' annotated parts of speech, while keeping the unknown candidates and the positions of the usable clues identical. This can distinguish a failure of exact word cues in readable writing from sensitivity to grammatical information unavailable for Voynich. Successful recovery on a readable control alone would not identify the manuscript language.
