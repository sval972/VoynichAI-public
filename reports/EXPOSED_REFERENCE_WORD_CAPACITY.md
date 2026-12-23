# How many correctly read words could these two small references corroborate?

With the correct normalized letters **and** the edition’s observed spaces supplied, all four Guizot suffixes and all four Sallust suffixes had at least two distinct eligible word types found only in the corresponding reference. That meets the planning requirement of three qualifying suffixes per author. Over the four suffixes, the maximum correct own-reference corroboration was **18 of 59 eligible occurrences** for Guizot and **19 of 72** for Sallust. The check measures vocabulary availability on exposed passages, before any attempt to decide whether a proposed reading is right.

Each cell gives **occurrences / distinct types**. An own match uses Voltaire for Guizot and Livy for Sallust. Own and other include shared matches. Author rows pool occurrences and take the union of types.

| Author and suffix | Eligible | Own match | Other match | Both | Own only |
|---|---:|---:|---:|---:|---:|
| Guizot 0 | 16 / 16 | 5 / 5 | 0 / 0 | 0 / 0 | 5 / 5 |
| Guizot 1 | 15 / 13 | 5 / 3 | 0 / 0 | 0 / 0 | 5 / 3 |
| Guizot 2 | 15 / 15 | 5 / 5 | 0 / 0 | 0 / 0 | 5 / 5 |
| Guizot 3 | 13 / 13 | 3 / 3 | 0 / 0 | 0 / 0 | 3 / 3 |
| **Guizot pooled** | **59 / 54** | **18 / 16** | **0 / 0** | **0 / 0** | **18 / 16** |
| Sallust 0 | 18 / 18 | 5 / 5 | 1 / 1 | 0 / 0 | 5 / 5 |
| Sallust 1 | 16 / 16 | 4 / 4 | 0 / 0 | 0 / 0 | 4 / 4 |
| Sallust 2 | 18 / 18 | 5 / 5 | 0 / 0 | 0 / 0 | 5 / 5 |
| Sallust 3 | 20 / 20 | 5 / 5 | 0 / 0 | 0 / 0 | 5 / 5 |
| **Sallust pooled** | **72 / 71** | **19 / 18** | **1 / 1** | **0 / 0** | **19 / 18** |

The same eligibility rule yielded 716 reference types in 1,077 Voltaire word occurrences and 900 in 1,126 Livy occurrences. The one Latin suffix word that matched the French reference did not match Livy. These figures cannot bound how many arbitrary dictionary hits a wrong reading might produce.

The method and code were frozen at c3cd1a6fad. The existing address-restricted whitespace adapter round-tripped all 72 reference segments and eight suffixes. Each counted word had two observed internal whitespace boundaries and at least four letters, and its interior contained only assessable nonbreaks. Separate scans agreed on every word. Aggregate checks reproduced 118 whitespace boundaries among 572 assessable Guizot slots and 91 among 567 Sallust slots. No words, keys, private predictions, or added passages were exported. The sources are edited digital text, one reference and one practice author per language. Meeting the threshold licenses only planning explicit wrong-reading controls. [Frozen eligibility and prior work](../experiments/EXPOSED_REFERENCE_WORD_CAPACITY.md) · Numeric results
