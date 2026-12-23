# E524 — Context helps in the weaker equal-length character-swap control

The registered five-character-context prediction passes all six internal source-group controls. Each model trains on the other five groups and ranks the supplied literal truth plus 64 fixed letter-swap alternatives. Every alternative has the same character/event count, spaces and sentence boundaries. The prior's two-character and five-character versions place truth strictly first in every group; the character-frequency baseline does not. Total and mean ranks agree here because event counts are equal.

| Internal group index | Evaluated segments | Actual rank, unigram | Actual rank, context 2 | Actual rank, context 5 | Context 5 actual minus best wrong, log units |
|---|---:|---:|---:|---:|---:|
| 0 | 79 | 4 | 1 | 1 | 114.0052 |
| 1 | 44 | 9 | 1 | 1 | 20.6593 |
| 2 | 146 | 7 | 1 | 1 | 24.1909 |
| 3 | 104 | 6 | 1 | 1 | 83.8653 |
| 4 | 116 | 5 | 1 | 1 | 60.8173 |
| 5 | 28 | 10 | 1 | 1 | 14.7899 |

The length-only baseline ties all 65 readings in each group. There are 384 wrong trial mappings across the six controls, selected before fitting by the frozen hash rule from eligible literal letters. Training support must be at least 20 occurrences; each letter is observed in the evaluated group. Full eligible lists, source identities, selected pairs, fitted counts and all transformed strings are preserved. Each swap is reversible and exchanges two codepoints rather than adding/removing text.

This is useful evidence that local context can add information beyond frequency and length on this narrow task. It does not overturn E522: these swaps can produce dictionary-invalid words, whereas E522's alternatives were all dictionary-compatible and almost entirely correct. The six groups are already exposed PRIOR_TRAIN, conservatively coupled by title prefixes; they are not fresh validation and independent textual provenance is unestablished. The truth is explicitly supplied among a finite list, not recovered from unrestricted cryptanalysis. No historical cipher or Voynich glyph model is proposed.

Removing truth still makes raw ranking choose a wrong alternative. No calibrated abstention rule exists. Higher likelihood or a margin does not certify that a true key is present or that a reading has the right meaning.

Sixteen correctness fixtures pass. Independent pair selection, source-group exclusions, full event-count construction, Unicode translate/involution and suffix arithmetic reproduce all six models and 100,815 per-segment scores, aggregates and ranks. All three storage guards are clean. The producer and auditor each finish in about 15 guarded seconds, below the conservative estimate; results occupy about 46.8 MB before report/seal metadata. No GPU/Azure, protected text, native views, source repair or model tuning occurred.

Next freeze a genuinely previously unopened external validation control before acquiring its values, using the unchanged model, parser, coverage gates and score rules. Evaluate useful prediction and equal-length controls without tuning on that result. Retain the harder known-source failure and missing-answer limitation. The manuscript's unknown physical units and broader cipher mechanisms remain separate unresolved questions.

## Plain-language explanation

**Question.** Does context help when a shorter reading cannot win automatically?

**Approach.** We swapped pairs of letters while keeping all lengths fixed. For each source group, the model learned only from the other groups, then compared the unchanged reading with 64 altered readings.

**Findings.** Context selected the unchanged reading in all six groups. Letter frequency alone did not, and length could not distinguish them.

**Limitations.** Swapping letters can make obviously unfamiliar words. This is easier than choosing between almost-correct readings made entirely of dictionary words, where the previous test failed. These sources had already been inspected, so this is an internal method check.

**Next step.** Freeze the next evaluation and test unopened external text. Keep the earlier failure visible; this positive control does not decipher Voynich.
