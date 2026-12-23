_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E498 — Forward pruning finishes two exclusions and returns high-fit but wrong keys

The same718known Sanskrit word occurrences/219units and three E494dictionaries were retested with qualified necessary forward pruning. The full-source arm returns80complete compatible keys but reaches250,000word checks and remains CENSORED. Actual key not returned: P2FAIL under this bounded search, not evidence that the actual encoding is impossible. The first-word-removed and next-source dictionary arms now exhaust their searches with zero keys. These are conditional model/dictionary exclusions, not language or script rejections.

Every returned key reads all718words into the full-source dictionary. Yet none is the actual key or reconstructs every actual word:18keys get709exact words,33get710,20get711,eight get712andone gets713. Thus actual word identity is98.7–99.3%, stillfive to nine wrong words per key. Complete dictionary fit does not certify the key or every reading. Counts concern already-exposed knownTRAINand a supplied full vocabulary, not native translation accuracy.

Full-source nodes378,757/gate calls37,827/pruned branches713,288; removed-answer51,853/21,411/183,460; next-sourceinitial relaxation fails after399gate calls, zero search nodes. Main718occurrences remain;473distinct forward constraints are shared only as a derived cache view. Additional gate-call budget and static-index improvements mean CPU budgets are not identical toE494; observed producer body15.10seconds versus603.62previously is a local execution comparison, not a general speed guarantee.


Next diagnose disagreement/changed-unit coverage and formal identifiability in the known source. Find whether rare isolated units or boundary ambiguity permit alternative keys even with all word constraints. Do not increase old limits merely to select the known actual answer, and do not treat the high-fit list as native meaning evidence. E494andallpreviousfailedcasesremain unchanged.

## Plain-language explanation

**Question.** Does rejecting impossible partial guesses earlier help the whole-text search?

**Approach.** We reran the same known text and dictionaries with the verified check built in.

**Findings.** The run became much faster locally. Both misleading dictionaries finish with no key. The correct dictionary yields80possible keys, each fitting every dictionary constraint, but each misreadsfive to nine known words and none is the real key.

**Limitations.** Even99%word identity on a known artificial encoding does not mean we decoded Voynich. The search is unfinished, and dictionary fit alone cannot certify meanings.

**Next step.** Identify exactly which words and unit relationships remain ambiguous, then decide what additional evidence or model restriction is justified.
