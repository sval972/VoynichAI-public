# Grammatical tags help recover hidden names in Latin, while literal cues succeed in Gothic

## Plain-language account

We hid two word identities at a time in two readable medieval corpora. Both names had the same length, end characters, frequency and positions on the assessment page. We kept both candidates and the surrounding clue positions fixed and trained on different sentence blocks. One classifier saw the spellings of the neighboring words. The other saw the grammatical categories supplied by the editors. Copies and one-edit neighbors of either candidate were always erased.

In Latin, both grammatical-category classifiers passed the accuracy and probability criteria. In Gothic, the unordered literal-neighbor classifier passed. Neither corpus gave the predeclared advantage for directed grammatical tags over directed literal neighbors. The Latin tag model gave better probabilities but selected the correct name less often. In Gothic the point differences favored literal neighbors on both measures.

| Corpus | Questions / groups | Unordered literal accuracy / bits | Directed literal accuracy / bits | Unordered tag accuracy / bits | Directed tag accuracy / bits |
|---|---:|---:|---:|---:|---:|
| Latin | 312 / 48 | 76.0% / +.179 | 76.6% / +.042 | 71.6% / +.176 | 72.1% / +.145 |
| Gothic | 195 / 47 | 78.9% / +.327 | 80.1% / +.185 | 70.9% / +.130 | 71.8% / +.104 |

Bits are gains per labeling over equal odds. Groups receive equal weight. The lower 95% group endpoint for Latin unordered literal gain was −.041 despite 76% accuracy. Gothic's comparable lower endpoint was +.094. This distinction matters because an occasional confidently wrong guess can outweigh many correct guesses.

When the two candidate words had different unambiguous grammatical categories, directed tag gains over blind were +.276 bits in Latin and +.352 in Gothic. When the candidates had the same category they were −.029 and −.149. There were only 113 different-category Gothic cases and 146 same-category Latin cases, below the 150-case gate. These descriptive comparisons do not establish a cross-language grammatical rule.

## Relevance to Voynich and verification

For the two adequately sampled Voynich readings in E2274, unordered literal accuracy was 51.1% and 49.2%, compared with 76.0% and 78.9% here. This is a difference between these samples on a truth-known task. The two readable texts differ in genre, script, frequency distribution and annotation. Artificial 25-sentence pages differ from the manuscript's retained lines and physical leaves. The number of occurrences available for learning a word or its neighbors may also differ. No language family or encryption procedure can be inferred from the difference alone.

The auditor independently checked the literal scores against the manuscript study's classifier and verified the remaining probability mass in both projections. Summary SHA256 values are 4480135dbf96f6a09435ee2a016a2faae24c44800358dd76ed5a04e7b80ab756 for Latin and 077cf14d3fd9f3825e00056ec0f06a9257e0ed43a1b6a00d75eeb6489a75467b for Gothic. Each historical training file was admitted once per phase. Freeze ca39291451672ded87be9b4485136abae62d70c9. No fresh manuscript or protected material entered. [Protocol and source roles](../experiments/E2275_READABLE_HIDDEN_CONTEXT.md)

## Cycle 31 review

Word-pair recurrence across opposite faces gave no robust relationship after shape and frequency were held fixed. Context from other physical leaves gave poor manuscript word-name recovery. The readable controls show that at least one specified model can succeed in each known corpus. They also show how a negative probability criterion can coexist with a high correct-choice rate.

The next cycle will ask whether differences in exposure to each candidate and its neighbors can account for the observed accuracy gap. Replace the hash-selected pairs with the exact average over possible disjoint pairings. A consistent one-to-one renaming of letters preserves spelling equality, edit distance, counts and context, but can change a hash-selected pair. Averaging over pairings removes that artifact. Match the available fitting and assessment evidence before making a comparative claim. No independent breakthrough is established. The f111r.14 physical inquiry still awaits its specific image exception.
