# Physical leaf pairing carries across writing conventions, with little signal from unfamiliar words alone

## Plain-language account

We took two nearby manuscript leaves with the same catalogue categories and tried to match their fronts with their backs. The fronts were recorded in FSG and the backs in EVA. We learned how to convert between these systems on other parts of the manuscript. None of the candidate leaves, or their neighbors in the same eight-folio band, supplied training pairs.

Using all available words, the conversion favored the correct pairing about 83% of the time for ZL and 84% for IT, counting ties as half. A random word from a front had about two additional chances per thousand of matching one from its own back. Retrieving a previously seen whole word gave essentially the same advantage. Once both sides were restricted to words absent from the training stock, there was no reliable pairing advantage. The physical association survives changing transcription systems. The stricter tests leave open how much is specific to individual unfamiliar spellings or a shared subject.

## Results

| Reading and selection | Leaves / leaf pairs | Correct-pair choice | Extra exact matches per 1,000 | Gain above shape expectation per 1,000 | Whole-back tail for exact margin |
|---|---:|---:|---:|---:|---:|
| ZL all words | 17 / 18 | 83.3% | 1.937 | 0.981 | .0035 |
| IT all words | 21 / 25 | 84.0% | 1.939 | 0.891 | .0035 |
| ZL unfamiliar | 17 / 18 | 63.9% | 0.101 | 0.089 | .2415 |
| IT unfamiliar | 21 / 25 | 64.0% | 0.043 | 0.690 | .4220 |

The true pairings beat whole-back randomization for all words. The extra gain above the shape expectation in that panel had positive single-leaf omissions and shape-renaming tails .0005/.005, but both effect sizes fell short of the frozen one-per-thousand threshold. Nearest-word retrieval gave all-word margins 1.978/1.990 per thousand. Retrieval is structurally unable to hit an unseen target, so its zero score there provides no extra positive evidence. Pair choices can share a leaf. Their percentage alone does not provide an independent-trials test.

The leaf groups have known physical identities and matching recorded hand, illustration and Currier categories. An eight-folio band controls broad location. It is not documented quire membership. Physical pairing supplies an answer key about location, without revealing any word's meaning. These development readings have common editorial history.

## Reproducibility and next step

The [protocol](../experiments/E2291_CROSS_READING_LEAF_PAIRS.md) was frozen at `ce6469ab19711973a65a3b08d588c72bb31a08db`. Auditor and producer matched all candidate strata, assignment draws and [summary](../results/E2291/producer_summary.json), SHA256 `66ed891e655d5947468366ed2a15f94e864723bb2e5e5f9dfb2cdf3e59c61252`. Audit included all nearest-edit ties, direct integer word-match numerators and independent evaluation of the shape expectation. All ten derived-input admissions closed.

Park physical word pairing on this roster. The next recoverability question reverses the information flow. If only the corresponding pages or lines are known and the words are unordered, can their occurrence patterns teach a sign conversion that produces unseen words on different leaves? A known physical pairing alone would then supply a measurable part of the information required for a cross-reading key. The published word-rank comparison supplies a positive reference.
