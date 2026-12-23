# First appearances and final counts explain much of the apparent short-range reuse

## Plain-language account

When a word repeats on a back page, does the most recently used vocabulary predict its spelling better than all earlier uses counted equally? A modest preference for recent words improved the score in each of three transcriptions. The stricter test gave the frequency model every spelling's first position and final count, then let it rearrange the repeats. The fraction of repeats within eight words of their last occurrence was only about one percentage point above its expectation. None of the three differences passed the predeclared test.

| Reading | Target leaves / informative leaves | Informative returns | Extra bits predicted per informative return | Range including each leaf omission | Close returns, observed / conditional mean | One-sided tail |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 10 / 10 | 367 | .0219 | .0081–.0285 | 30.70% / 29.51% | .294 |
| IT | 16 / 15 | 1,229 | .0871 | .0248–.1036 | 36.94% / 36.02% | .271 |
| FSG | 28 / 28 | 1,416 | .0364 | .0086–.0449 | 45.04% / 43.89% | .199 |

The decision required both a mean gain greater than .02 bits with positive omissions and a conditional tail of .025 or less. All three scored above the gain threshold and missed the timing threshold. Equal leaf weighting gives short and long eligible pages the same influence. E1685's stricter slot-compatible two-candidate analysis lacked physical-group coverage. This broader causal comparison uses all previous tokens and separately conditions the timing check on the full observed vocabulary. It leaves historical recency versus stable word preferences unresolved.

## Why both generators remain incomplete

The two generators introduced identical spellings in identical slots. Changing when they reused them could never change the simulated vocabulary size. Both generated **fewer distinct words and more exact within-line repetitions** than observed in all three readings. The independent-word reference missed both in the opposite direction. For example, on FSG pages, observed distinct spellings per token averaged .750. The two return generators gave a .475–.650 envelope and the independent reference gave .822–.851. The observed within-line fraction of exact pairs was .0144, below .0246–.1114 for cumulative frequency and .0361–.1429 for recency. The same return generators still made too few one-substitution pairs in FSG and ZL. None of the nine model/reading combinations covered all seven diagnostics.

Against independent word draws, cumulative frequency changed prediction by +.0032, +.0094 and −.0678 bits per word in ZL, IT and FSG. Recency then added +.0032, +.0074 and +.0029. A reliable claim about either historical writing procedure would need to explain the diversity and spelling relationships as well as these small score differences. No language or semantic reading follows.

## Reproduction and next question

The audit reproduced all 16,038 simulated page digests, per-leaf integer diagnostics, score checks and the timing comparison. The four restricted training sources were admitted once in each phase. The producer ran for 39.94 seconds and the auditor for 31.25 seconds. Result SHA256 5f16354180c05a0d25e14b7f45b7864ccf2a61eca78000fb98bd420e930adb7a at freeze fd2d0c33acf96bd2e259912659355da9ad77ff6e. The two phases use the same simulation algorithm and seeds. Missing and omitted words limit the interpretation of token distances. The training material has extensive prior exposure and the three readings overlap. [Frozen protocol](../experiments/E2272_LEAF_RETURN_PROCESS.md)

Next hold the entire observed pattern of exact repeats fixed and ask whether the placement of *different* but similar complete spellings still carries information. That tests a source of local structure which tuning the timing of exact returns alone cannot resolve.
