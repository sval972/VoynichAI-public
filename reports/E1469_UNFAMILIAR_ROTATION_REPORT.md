# E1469 — The recorded starting point also wins on unfamiliar orders

4 November 2026, cycle 79 block 3. `DIRECT_ADVANTAGE`,
independent `AUDIT_PASS`. Frozen in `6fd47a80e2`.

## Plain-language account

The earlier test favored recorded line-final spellings over
two fixed rules that move one sign across the word. It used
words whose circular order was familiar to the fit. Here we
kept only words for which no rotation appeared among the
interior words of the fitting groups. The comparison used a
spelling model learned from short sign sequences and word
endings. It assigned probabilities to each possible starting
point in the supplied circular order.

The recorded spelling again scored better than both moves
in each transcription. On line-final targets the advantage
was about 15.5 to 16.4 bits per word. The second-to-last
control also passed. This extends the constraint on the
two obligatory moves beyond recall of whole spellings.
The absolute score gap depends on the fitted spelling law,
and this analysis does not predict which circular orders
occur. It falls short of an intermediate breakthrough.

## Frozen results

Direct minus movement in equal physical-group bits per
scored word, with paired 95% ranges.

| Role / contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Final, direct over first to end | +16.415 [+14.294, +18.414] | +15.490 [+13.083, +17.969] |
| Final, direct over last to first | +15.559 [+13.722, +17.353] | +15.840 [+14.498, +17.377] |
| Penultimate, direct over first to end | +15.565 [+13.618, +17.472] | +15.983 [+14.184, +17.744] |
| Penultimate, direct over last to first | +18.819 [+16.345, +21.220] | +19.271 [+17.120, +21.338] |

On the final targets, first-to-end minus last-to-first is
−.856 ZL [−3.544, +1.561] and +.350 IT [−1.775, +2.396].
The two moves remain unresolved relative to each other.
The table uses only unfamiliar circular orders with at
least three distinct phases. Final support is 289 of 682
ZL and 575 of 1,575 IT, across 41 and 44 groups. Control
support is 177 and 315, across 38 and 42 groups. The
familiar finals (325/795) and short or periodic finals
(68/205) are preserved without scores. All four support
gates pass. The size of the gain cannot be compared directly
with E1468, which used a different fit and target set.

The audit used the alternate E1377 rational spelling law,
independent rotation construction, and fold subtraction.
It reproduced all target identities, exclusions, conditional
probabilities and group summaries. Four exact TRAIN passes
closed. Producer 2.47 seconds and auditor 1.58 seconds.
These are related transcriptions of one manuscript and
reused development groups. No reading, sound or language
claim follows.

## Next decision

Screen an exact factorization of the unfamiliar-order law.
In the stopped two-sign context model, every phase uses
the same full product of circular three-sign transition
probabilities, with two terms crossing the cut removed.
The start and termination probabilities add a separate
factor. Normalize the edge factor and inverse cut factor
separately, and compare each with their product on the
same unfamiliar orders. The full product must reproduce
the E1469 conditional scores. This can distinguish a
preference for recognizable written edges from a preference
to avoid implausible transitions across the chosen break.
Keep all phases and fixed weights, with no new move search.

[Protocol](../experiments/E1469_UNFAMILIAR_ROTATION_PROTOCOL.md) · Closure
