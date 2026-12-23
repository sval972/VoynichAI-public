# E2253 | Four choices per spelling suffice, and some spelling needs four

## Plain-language account

Earlier work showed that assigning one fixed dictionary form to each spelling could explain at most about 78% of the local one-letter relationships, even with freedom to choose one transcription per line. We asked whether those conflicts actually occur *within* a word occurrence, or whether they arise because the same spelling appears in different surroundings.

Across the 679 shared training records, every one of the 371 ZL and 390 IT relationships could be explained while keeping one interpretation for each occurrence. A single dictionary offering at most **four** choices per spelling achieved this in both transcriptions at once. Four is the exact minimum for complete coverage in each whole transcription. In both, different records force the written form `shedy` to take each of four distinct spellings as its dictionary form under the rule: `lshedy`, `shedy`, `sheedy` and `shey`. A three-choice list cannot meet all four obligations. The upper bound is a saved list and an explicit assignment to every participating record.

These are possible *spelling labels*, not word meanings. The assignments were chosen after seeing every relevant relationship. We know the conflicts span records, and we know the exact capacity a context-sensitive table needs to fit this material perfectly. How often a smaller list would fail, which choice a writer would make, and whether the four obligations recur elsewhere are separate questions. The most informative next check is whether a frozen training list and its specific forced alternatives carry to records outside the fit, with a control for the extra choices any larger dictionary gains.

## Bounds and checks

| Fit scope | Affected spellings | Minimum required maximum list size | Lost pairs at that size | Number of spellings individually requiring at least two choices |
|---|---:|---:|---:|---:|
| ZL_EVA | 203 | 4 | 0 / 371 | 32 |
| IT_EVA | 205 | 4 | 0 / 390 | 31 |
| One table serving both versions | 215 | 4 | 0 / 761 | 32 |

The combined total counts the two related views separately; it is not a sample of 761 independent events. The exact floor of four comes from four singleton obligations on the same spelling. The constructive certificate re-evaluated every weighted pair using one label per spelling per record. Since this table already covers both versions, it covers every whole-record combination with zero losses, including every physical-group omission. This does not prove that every mixed record choice needs four. The original E2249 single-label bound retains its own denominator and interpretation. The four-choice certificate does not minimize the number of entries overall or the number of ambiguous word instances.

The native result matched across independently enumerated contact-conflict checks and both source admissions, SHA256 a401d37127db18dcd87574804632d99e238a629b2f32603092b568ac2e3a722f. Freeze eb30ae667acc45821cdfeb0c42e6c8bddb932a84. The compact record tables include every paired record and both previously exposed TRAIN views. All original admissions closed; one new output read was used for this summary. No protected data or images. This is a verifiable intermediate mechanism constraint on adaptive training evidence. Independent confirmation, focused novelty assessment, historical plausibility and meaning remain outstanding.
