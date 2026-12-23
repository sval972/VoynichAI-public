# Internal repeats constrain a proposed spelling but missed the practical threshold

**Park this comparison.** At 1,154 word tokens the marker encoding excluded 3/3 altered profiles in Genesis, **1/3 in Exodus** and 3/3 in Leviticus. The [frozen rule](../experiments/SQUARE_PROFILE_LATIN.md) (1ad2f92cbc) required at least two per book. Every required control was available. All 18 genuine book × size × encoding combinations passed, a necessary implementation check.

## What was tested

Only the exposed E055 Latin prefixes. For each book and size the first three distinct admissible changes each exchanged two letter classes in two word types. This preserves the complete pattern of repeated letters in each word, the word partition, all letter totals and the total number of adjacent equal pairs. It changes **which anonymous frequency profiles require those pairs**. An independent process received shuffled ciphertext words and anonymous counts. It checked whether each required letter could own a different fixed string with enough copies and doubles, at a total cost within the available space. [Proof and independent checks](SQUARE_CAPACITY_INVENTED.md).

All 54 changed trials passed both simpler checks, frequency with length alone and the raw count of internal squares. The same controls recur under the three encodings. In the table **H** means too few distinct possible strings for a subset of requirements, **L** means even the cheapest assignment is too long, and **·** leaves the question open. Each triple follows the frozen control order. Numbers in parentheses count additional exclusions out of three.

|Book|Tokens|Source letters|Equal pairs|Raw squares A / B / C|Literal A|Marker B|Five-bit C|
|---|---:|---:|---:|---|---|---|---|
|Genesis|315|1586|26|26 / 26 / 7657|HHH (3)|·HH (2)|··· (0)|
|Genesis|1154|5888|85|87 / 87 / 27730|HHH (3)|HHH (3)|··· (0)|
|Exodus|315|1833|26|32 / 33 / 8896|HHH (3)|HHH (3)|··· (0)|
|Exodus|1154|6033|102|114 / 119 / 29009|LHL (3)|·H· (1)|··· (0)|
|Leviticus|315|1780|37|39 / 39 / 8834|HHH (3)|HHH (3)|··· (0)|
|Leviticus|1154|6607|121|126 / 137 / 32466|HHH (3)|HHH (3)|··· (0)|

The two cost exclusions in literal Exodus require at least 102 extra positions with zero available. In marker Exodus the middle control requires three distinct strings where only two qualify. The first and third need at least 1,020 extra positions, **exactly** the 7,053 − 6,033 available. Equality cannot exclude them. The genuine minimum there is 918. No whole segmentation follows from these separate capacity checks. Dense binary coding supplies many accidental repeats and no additional rejection here.

## Integrity and scope

All controls and independently inverted true encodings were checked before comparison. Pre-solver commitment ad4283d19f736d174ea7cf8268bde132390cc5a74e4d0a909933ab31d0318f05 matches the anonymous output, SHA-256 2042927e93f1079415d836125d9a69c0d5f48e92a7be39ce2fe3a3ad8248efce. Independent capacities, full shortage neighborhoods and assignment cost proofs checked. Counts rechecked from the summary. One run, 0.53 + 9.23 CPU seconds, 31,666,176 peak working-set bytes in the larger process. No mismatch, unavailable slot or retry.

An exclusion concerns that exact anonymous profile under fixed distinct nonempty word-internal emissions. Survival need not be an error. Another encoding might genuinely fit. The books share an edition, lengths are nested and changes are deterministic examples. These results estimate neither a language distribution nor real doubling rates. No native transfer or change to the pending fixed-string protocol.
