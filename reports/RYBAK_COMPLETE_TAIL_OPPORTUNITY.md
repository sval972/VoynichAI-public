# Can the earlier part of a word choose its complete tail?

**Only two held sheets per witness had any transferable training support.** With two different earlier prefixes and two different tails available in training as well as testing, IT retained two held sheets and ZL one. At these margins even a fourfold association in a favorable synthetic example gave only 12.7% and 14.3% detection. Close this proposed forecast at feasibility. No native prefix–tail assignments were scored. [Frozen rule](WHEEL_WINDOW_AND_TAIL_RULES.md) · Separate anonymous margins

The model here is Rybak's order-three character generator with repeat and citation disabled. E2144 tested the final sign at a matched two-sign context. The new prediction concerns the entire remaining tail of length at least two. The source pads the start of every fresh draw, samples from counts at the last three characters and stops at the end marker, a missing context or the 30-step limit. It omits an empty draw and continues with the next attempt. For lengths 6–29 and a pivot after four characters, let A and B be distinct prefixes ending in the same three characters. The conditional probability of any complete tail x, **including its termination**, is then the same after either prefix. Thus P(Ax)P(By)=P(Ay)P(Bx), including possible zeros. Conditioning on a nonempty draw multiplies both products by the same factor. Actual word probabilities from the artificial trained order-three model satisfy this identity even with unequal frequencies, repeated words, short draws and empty output. [Pinned generator, lines 44–96](https://github.com/karolrybak/voynichese/blob/7224d020ff6e91d9e2ceae30794838d37310b63a/analysis/generate.ts#L44-L96) · [Earlier exact source comparison](RYBAK_FRESH_WORD_EXCHANGE.md) · [E2144](E2144_OPENING_INFORMATION_AT_FIXED_END_CONTEXT_REPORT.md)

| Literal EVA opportunities | IT | ZL |
|---|---:|---:|
| Eligible words, repetitions retained | 1,125 | 1,101 |
| Fitting cells with two prefixes and two tails | 5 on 2 sheets, 23 words | 5 on 2 sheets, 21 words |
| Held cells with two prefixes and two tails | 9 on 6 sheets, 31 words | 9 on 6 sheets, 28 words |
| Held cells with any prefix and any tail also in fitting | 3 on 2 sheets, 15 words | 3 on 2 sheets, 14 words |
| Held cells with two of each also in fitting | 2 on 2 sheets, 11 words | 1 on 1 sheet, 5 words |

Each cell fixes physical sheet, illustration section, early/late rank, word length and the three characters before the pivot. The 22 fitting and 22 held sheets were fixed by the earlier geometry split, with E2401, E2402 and the other reserved addresses removed. SQL accumulated the prefix and tail margins separately. Only sorted multiplicities and counts of identities shared with fitting were released. Neither a marginal overlap nor two overlaps on each side guarantees that the fitted score actually varies. No vocabulary filter or whole-word witness-agreement requirement was added. Existing source coverage, certainty, endpoint and protected ch/sh masks remain selective. For example a bench formed across the pivot can cause that pairing alone to be masked. The exchange identity applies to fresh draws; a comparison on this roster would concern the admitted readings. IT and ZL share physical writing. [Projection](../tools/narrow_space_projection.py) · [Intake](../tools/wheel_window_tail_census.py)

The forecast would sum log(1 + fitting joint count) over each held assignment and compare with permutations of the same complete tails within cells. To quantify resolution without learning any actual joint count, grant an independently known synthetic training preference for the rarest prefix and tail, each occurring once per eligible cell. This deliberately gives the predictor their identities in training wherever any overlap could exist. Under the fresh law their match has probability 1/n in a cell of n positions. Reweight matching assignments by odds k. An equally valid alternative copies whole words from a stocked donor list with k copies of the preferred word for each baseline copy, retaining all repetitions. Conditional on the same margins this gives identical assignment odds. Both were checked by exact finite enumeration. [Sensitivity code](../tools/wheel_tail_resolution.py) · All odds and exact null expectations

| Odds favoring the learned match | IT probability of detection | ZL probability of detection |
|---|---:|---:|
| 1 (fresh, no association) | 0.83% | 1.00% |
| 2 | 3.81% | 4.44% |
| 4 | 12.70% | 14.29% |
| 8 | 29.84% | 32.32% |
| 16 | 51.33% | 53.89% |

In this calibration a 5% one-sided exact test requires all three exceptional pairings per witness. The null expectations are 37/60 and 13/20 matches. The first integer odds attaining 80% power are 52 and 48 respectively. These are resolutions for this specified alternative with independent fresh draws, not universal bounds for all possible fitted tables. At fourfold odds the probability of passing in both witnesses cannot exceed 12.70% even if the two perfectly favor one another. Sheet-correlated copying can reduce independent information further. A copied association and an earlier-prefix spelling choice remain observationally compatible. No new registration.
