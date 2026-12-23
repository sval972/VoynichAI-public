_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Does room above a word predict how tall its gallows is?

**Park at coverage.** Only one personally checked word/sign position repeats in ordinary interior writing on the same eligible physical leaf. Both instances are on f.111. Even allowing different line lengths between the witnesses, no personally checked interior repeat retains the identical word at the recorded ordinal in both IT and ZL. One leaf and one word cannot separate local layout from a peculiarity of that leaf or word. No manuscript height, upper-ink depth or association was measured.

## Sources and earlier work

The June 2025 *Single Leg Gallows* discussion already proposes that room above affects gallows height and specifically names f.111v. A 2020 discussion notes tall signs entering the line above and considers whether the upper writing accommodates a pre-existing lower sign. This is a proposed quantitative replication with an identical-word/position match, two transcription witnesses, an actual-versus-translated upper-ink control and leaves as the sampling units. The sole surviving leaf before witness agreement was already discussed. E2361 tested sign alternation. Allen compared following-letter distributions, pen-stroke classes and page-level scribal measurements. None of those comparisons supplies this matched height estimate. [2025 proposal](https://voynich.ninja/thread-4741-post-67425.html) · [2020 examples and reverse ordering](https://www.voynich.ninja/thread-3165-page-2.html) · [E2361](E2361_GALLOWS_CARRY_DECISION.md) · [Allen’s stroke analysis](https://ryanallen.com/voynich/strokes.html) · [Scribe analysis](https://ryanallen.com/voynich/hands.html)


| Verification in 168 packages | Words | Letter rows |
|---|---:|---:|
| Owner traced, corrected or approved | 272 | 1,471 |
| Owner answered a reading question | 118 | 698 |
| AI placed | 11,475 | 63,664 |
| Machine placement checked by AI | 6,825 | 36,330 |
| Unchecked automatic placement | 4,044 | 17,925 |

## Opportunities

A site is one standalone k, t, p or f at an indexed position of the recorded letter sequence. A repeat requires at least two different occurrences of the identical sequence and sign position on the same physical leaf. Both occurrences must have the verification status assigned to the panel. The table gives **sites / repeat sets / leaves with a repeat**. A machine word never supplies the second personal observation.

| Stage | Personally checked | Machine only |
|---|---:|---:|
| All source positions | 245 / 6 / 5 | 12,194 / 1,394 / 74 |
| Interior prose word and line | 130 / 1 / 1 | 6,121 / 752 / 65 |
| Previous prose line with at least two locatable boxes on the same image | 127 / 1 / 1 | 5,995 / 737 / 63 |
| Local word agreement at the same ordinal, allowing unequal line counts | 53 / 0 / 0 | 3,691 / 468 / 55 |
| Strict IT/ZL line and address agreement | 25 / 0 / 0 | 1,757 / 224 / 35 |
| Strict agreement and room for a disjoint same-line control | 25 / 0 / 0 | 1,630 / 209 / 31 |

Interior requires P0/P1 prose, a noninitial and nonfinal paragraph line, and a word away from both line ends. The prior locus must be on the same page, in prose and not a paragraph ending. For strict agreement, both witness lines must be analysis-eligible with equal slot counts and matching word, locus type and ordinal. The map’s letter order then fixes the literal offset. A weaker local check with equal slot count leaves 43 personal sites and zero repeats. Before IT checking, 117 personal sites have horizontal room for an equal-footprint shifted control; only the same f.111 pair survives. This geometric availability is an upper bound: a box does not establish physical separation from nearby ink.

Allowing word edges and paragraph-final lines gives four personal repeat sets on three leaves before inspecting the upper line or cross-witness address. Including multicharacter map units containing a literal gallows adds no personally checked repeat to the unrestricted six. Those six span five leaves, all in quire 20. In ordinary interior writing a best-case leaf sign test has one unit and a minimum one-sided probability of 1/2. After witness agreement there is no leaf estimate. The 209 strict machine-only sets include 602 sites and 88 forms; 190 sets span different lines. They describe an unchecked expansion whose placement errors could themselves depend on crowding. They cannot validate the personal panel. The full inventory records word-level exclusions and site-level counts separately. Inventory and exclusions · Independent personal count

## Independent geometry check on generated lines

Twelve artificial leaves had four sloping line pairs apiece. The original binary composite raster was the measurement input. Peripheral ordinary-body pixels supplied the baseline and local scale was fixed by construction. A fixed-width footprint and two seeds anchored to the respective baselines assigned separate connected components to the upper and lower line. The predictor used the lowest assigned upper ink relative to the lower baseline. The outcome used only the top of the lower component. Equal-width translated footprints sampled the same line pair at the same scale and slope.

In the first rehearsal a fixed seed on the rounded baseline missed 16 of 96 sites. Allowing a one-pixel seed tolerance and anchoring the baseline to adjacent ordinary-body ink resolved those misses. The revised procedure recovered zero median height difference on every no-effect leaf and six pixels on every planted leaf. The mean product of the within-pair height and room differences was 60 square pixels at the true locations and zero after translation in the planted control; both were zero in the no-effect control. All 48 height changes left the room predictor unchanged and all 48 deliberately touching cases abstained. The translated controls were balanced by construction. Contact-based abstention can censor the tallest real marks preferentially; a real study would need coverage counts and sensitivity bounds for those omissions. [Synthetic procedure](../tools/upper_room_synthetic.py) · Results

Real writing would require independent baseline and scale estimates with the target top concealed, an outcome reader using Yale pixels with the upper line concealed, and abstention on unresolved touching ascenders/descenders or missing ordinary-body anchors. A trace would locate the site only. Scribes may have chosen words or starting positions to fit gaps, or written the upper line around an existing lower ascender. Even a replicated association would not determine writing order. Reopening needs independent, personally checked matched occurrences across multiple words and leaves, recoverable by both witnesses. The synthetic result cannot supply that support. No study ID or review packet was issued.
