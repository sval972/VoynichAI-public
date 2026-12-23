# E1240 — Exact local exchanges leave whole-spelling attestation unresolved

## Plain language

We paired manuscript words that had the same length, the same
two glyphs before the proposed exchange, and the same final
glyph. We swapped their endings without changing the combined
local spelling transitions or stopping events. Then we checked
which of the original and exchanged spellings occurred on other
training leaves.

The original forms had a small attestation advantage in both
transcriptions, with wide uncertainty. The fixed comparison
establishes neither an advantage nor practical equivalence.
The tested local model gives the paired placements exactly
the same probability. This test leaves open whether whole forms
carry extra constraints under that particular match.

The next study will check whether this comparison detects
whole-form structure in paired historical readings of known
language. That calibration can help interpret the manuscript
result without treating an attestation as a meaning.

## Frozen comparison

Freeze `23ce32ccab`. `UNRESOLVED`, independent `AUDIT_PASS`.
Attestation rates use noninitial words in the other four physical
folds. The primary averages over mutable words, then groups.

| Witness | Changed pairs | Groups | Original attested | Exchanged attested | Equal-group gain and range |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | 55 | 16 | 60/110 | 57/110 | .0243 [−.0986, .1442] |
| IT EVA | 184 | 23 | 230/368 | 221/368 | .0222 [−.0543, .1050] |

Both support gates pass. All 222 ZL and 694 IT formed pairs
remain in the record, including inert exchanges. The frequency
diagnostic is negative in ZL and positive in IT, with both
ranges crossing zero. Matching preserves the tested local law.
It does not assert that all forms or corpus words are exchangeable.
The adaptive TRAIN cohort and related witnesses limit inference.
No language, reading or certified breakthrough follows.

Three checks passed. Producer 1.30 s, auditor 1.57 s. Four exact
TRAIN frame passes closed. See the
[protocol](../experiments/E1240_LOCAL_SPELLING_EXCHANGE_PROTOCOL.md),
closure, and
[next decision](../experiments/20261104_CYCLE34_HISTORICAL_EXCHANGE_DECISION.md).
