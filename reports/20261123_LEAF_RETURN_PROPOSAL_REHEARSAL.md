# A concentrated vocabulary exposes a failure in new-word sampling

## Plain-language account

The planned test compares frequency with recency while forcing both generators to introduce the very same new words at the same times. On two invented texts with a concentrated vocabulary, the first implementation kept drawing words it had already introduced. It reached its 10,000-proposal limit even though unused spellings still had positive probability. Neither invented run completed. No manuscript file was read.

The scoring law passed direct enumeration of all three-word sequences from a five-word vocabulary. The conditional frequency model also assigned equal probability to valid rearrangements with fixed first uses and final counts. Those checks qualify the intended probabilities, not the failed generator.

Cycle 30 block 3. Preserve both failed output directories, code and test state. In the second and final preparation block, sample explicitly from the remaining known words and the character model's remaining probability. Keep the four historical sources closed until two opposite end-to-end decisions are qualified. A failure to make this exact proposal practical in this block parks the study. No change to mechanisms, thresholds or manuscript scope.
