# Capacity of two Latin prose editions

Seneca supplies at least four separate letters with sufficient continuous prose when ordinary paragraph breaks may be crossed. Cicero has sufficient volume even under the paragraph-only screen, but the existing exposure record leaves that work eligible for descriptive counts only.

| Source and screen | Numbered units | Paragraphs | Admitted letters | Disjoint 768-letter windows | Distinct units with capacity | Longest run |
|---|---:|---:|---:|---:|---:|---:|
| Cicero, strict paragraphs | 371 | 563 | 184,063 | 4 | 4 | 840 |
| Cicero, within numbered unit | 371 | 563 | 184,063 | 14 | 14 | 1,035 |
| Seneca, strict paragraphs | 124 | 2,359 | 590,900 | 0 | 0 | 588 |
| Seneca, within one letter | 124 | 2,359 | 590,900 | 203 | 92 | 2,564 |

Each maximum is the sum of the integer quotients of run widths by 768. Disjoint consecutive windows attain this number inside each run. Paragraph joins use only the same numbered unit and preserve editorial barriers. The freeze, invented tests and two source pins were committed at 9e8cd30e60 before either projection. Only aggregate numeric results left the projection. No passage was assigned.

| Barrier as counted by the frozen parser | Cicero | Seneca |
|---|---:|---:|
| Note | 0 | 1 |
| Quotation element | 132 | 970 |
| Foreign material | 13 | 1,103 |
| Uncertainty | 0 | 93 |
| Gap | 2 | 1 |
| Editorial intervention | 45 | 1 |
| Heading | 6 | 124 |
| Delimited island in ordinary text | 0 | 2 |
| Logical milestone | 103 | 0 |

Verse, unknown markup, nonprose, non-Latin characters, unmatched closing delimiters and nested-boundary counters were zero in both exports. The classification assigns the first applicable reason to an excluded element and skips its descendants. Counts describe how this screen parsed the edition. For example, the verse counter cannot be used to establish the absence of verse in excluded material.

The work identifiers are phi0474.phi055.perseus-lat2 and phi1017.phi015.perseus-lat2, respectively. The earlier Cicero translation and commentary exposure cannot be localized from the available noncontent record. Seneca remains a prospective source subject to a separate design and exposure decision. Many windows in one edited work still supply only one author. [Frozen screen](../experiments/TWO_LATIN_WIDTH_FREEZE.md) · Cicero aggregate · Seneca aggregate · [Editions, rights and exposure](FOUR_AUTHOR_CATALOG_INTAKE.md)
