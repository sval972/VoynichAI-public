# Evidence index

[Findings](FINDINGS.md) · [Worked examples](METHODS.md)

The project uses stable study numbers. The numbers below identify decisions in the research archive. They convey neither sample size nor the number of independent replications. Many reports are available in the [study index](STUDIES.md). Original full source downloads are excluded. [Record fingerprints](data/records.csv) list SHA-256 values for 55 original files, including all 37 decisions in the [25 December issue](NEWS.md). A fingerprint alone cannot verify a scientific claim.

The fingerprints refer to the exact Git blob contents before any local line-ending conversion, at research revision `abfe8f666461953ca8cd48b720925b0762e41b4d`.

The records cover the week through 25 December. The [interruption table](METHODS.md#which-interruptions-could-be-compared) also reports the later check of the two reasons for excluding 154 single-mark locations. A published file can differ from its original after preparation for release. Use the original fingerprints for source identification only.

## External collections

- Ryan Allen’s [Voynich glyph map](https://ryanallen.com/voynich/glyph-map.html), CC BY 4.0, provided the letter rectangles for E2417. The 22 November 2026 snapshot used ZL 3b identities and initial boxes from the Voynichese Project. No map files are reproduced here.
- [Yale, Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046) provides images of the manuscript. A folio is a leaf, with two sides. A gathering is a physical group of leaves.
- [Transcription inventory](https://voynich.nu/transcr.html) describes the available readings. The initial project inventory counted 5,385 ZL, 5,215 IT, 2,196 Currier/D'Imperio, 4,060 FSG and 5,367 Claston/v101 locations. The IT version used here preserves an older Takahashi reading through the interlinear tradition.
- [University of Arizona account](https://www.eurekalert.org/news-releases/624074) describes parchment sampling. The [conservation meeting account and correction](https://resources.culturalheritage.org/conservators-converse/2012/05/16/40th-annual-meeting-bpg-afternoon-session-may-9-3/) give context for the reported intervals. See the response by Paula Zyats.

These links identify sources. Consult each provider for terms and current versions. This edition includes selected CC0 [transcription records](EDITION.md). Scans and downloaded publications are excluded.

## How the tables were prepared

| Study | Starting point | Public calculation |
| --- | --- | --- |
| E030 | Strict native position table, signs m, r and n | Six rows of counts, with line-final counts conditional on token endings |
| E128 | Registered primary endpoint table | All four rows at the reported precision, with gains recalculated |
| E2365 | Two contradictory transition pairs described in the decision | Inclusive word-count limits and minimum possible period |
| E2404 | Eight panels of anonymous sign counts in the archived input | Within each caption, count occurrences of each sign, sort counts largest first and group equal profiles by panel |

The remaining studies in [the history](FINDINGS.md) are summaries. E2359 and E2405–E2406 concern recognition on controls, E2360 covers illustrated labels, E2412 and E2418–E2420 cover wording and repetition, E2417 and E2427 examine recorded spacing, E2429–E2430 and E2445–E2447 cover editorial boundaries, and E2448 examines which physical comparisons are possible.

AI systems assisted the research, implementation and preparation of this edition. Agreement between generated analyses is insufficient evidence of historical meaning. The runnable checks test specific numerical claims and assumptions.
