# How many word boundaries must interrupt a rotating dictionary?

## Plain-language account

Imagine writing each successive word from the next dictionary in a fixed repeating order. A skipped step shifts every subsequent word on the line, so several apparent word errors might trace back to one boundary. We tested how much that possibility can explain. Each physical leaf group could use its own dictionaries and cycle length, and every line could start anywhere in its cycle.

On the shared ranks of three readings, **at least 88 of 2,802 recorded gaps (3.14%) must interrupt ordinary rotation** if the same whole word always belongs to one dictionary. Twelve physical groups contribute. The lower bound exceeded 2.71% after omitting any one group. The three entire readings separately required changes at 4.06%–6.37% of gaps. These are counts forced by the recorded words. They do not identify errors made by a scribe or transcriber.

We also asked if one changed gap per line could suffice. For even-length cycles, the shared panel requires at least one line with two or more changes. FSG and IT showed this problem in eight and nine groups respectively. ZL and the shared panel showed it in just one group each. The number of lines needing several corrections under an odd-length cycle remains open.

| Reading | Interword gaps | Minimum affected gaps, any period | Groups contributing | Lowest fraction after dropping a group | Lines requiring ≥2 changes, even periods | Groups forcing ≥2 |
|---|---:|---:|---:|---:|---:|---:|
| FSG | 11,544 | 701 (6.07%) | 40 | 5.84% | ≥14 | 8 |
| IT | 11,091 | 707 (6.37%) | 30 | 6.15% | ≥17 | 9 |
| ZL | 4,308 | 175 (4.06%) | 18 | 3.80% | ≥2 | 1 |
| Shared equal-count lines | 2,802 | 88 (3.14%) | 12 | 2.72% | ≥1 | 1 |

The denominator includes *every* gap on each eligible line, even when a word had to be excluded because it appeared twice on that line. Each counted proof uses different physical gap slots. Across lines, two appearances of the same retained word constrain how many steps can separate their phases. Cycles of those constraints force the errors in the table. An auditor recomputed the integer discrepancies and checked all gap sets for overlap. A separate enumeration of word phases for frequent words gave the multiple-change counts. None of the counts needs a sample of comparison languages or a fitted probability model. They are conservative lower bounds on the retained training data and need no claim of transcription independence.

The result limits the exact model of rotating, disjoint whole-word dictionaries; changed word identities, overlapping dictionaries, and other word divisions can escape it. It establishes neither the historical mechanism nor a language. Next screen for a small eligible physical example of the rank assumption, then change research families. The direct manuscript question is whether an apparent mismatch in word spacing is also visible in the ink.

[Protocol](../experiments/E2300_CLOCK_BOUNDARY_ERRORS.md), freeze `7e48011966131715d6380f0b1a1e488c4d7fbd51`. Both passes closed. Audited results, SHA256 `827ef8edaf8fec25e76e7178cf86144f9f4d5e2f4e553a2223260c6bfcfbff41`.

## Source coverage clarification

The source projection omits the original first word of each line. The 2,802 gaps are between retained words. The free line starting phase absorbs that omission; the table gives no fraction for gaps before the first retained word.
