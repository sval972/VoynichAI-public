# E1650 — Piece count helps overall spelling but loses on unfamiliar words

## Plain-language account

The spelling model gives each piece a probability based on
its own shape. We asked whether it also helps to know the
word's total length or the number of pieces it contains.
The length was supplied. The model had to average over
all possible piece counts because actual boundaries were
withheld. Both new rules used the same effective weight
of training examples for each candidate shape.

Piece count helped overall in both transcriptions. The
advantage reversed on unfamiliar words. Both new rules
scored much worse there, and both still missed the measured
sign-rate checks. The overall score appears to benefit from
regularities shared with familiar spellings. It does not
establish a general spelling rule. Next test an observable
that uses typed signs and their spacing without the learned
piece boundaries.

## Frozen evidence

Both gates pass on 5,000 and 12,676 words, including 1,300
and 2,557 unfamiliar spellings. Alternative contexts differ
on 4,943 and 12,509 words overall and 1,292 and 2,553
unfamiliar words. Complete probabilities sum the same width
menu and use positive probabilities.

| View and cohort | COUNT − BASE [range] | LENGTH − BASE [range] |
| --- | ---: | ---: |
| ZL all | +.20958 [.10588,.31434] | +.03183 [−.07423,.13276] |
| IT all | +.33677 [.25632,.40833] | +.11859 [.03452,.19617] |
| ZL unfamiliar | −.79760 [−1.06677,−.55247] | −.87317 [−1.15182,−.62938] |
| IT unfamiliar | −.60299 [−.73333,−.48982] | −.61417 [−.77212,−.42678] |

Units are equal-group bits per word. COUNT also beats LENGTH
overall by .178/.218, while their unfamiliar ranges include
zero. The required joint score winner is unresolved. All
laws fail both the necessary rate panel and the independent
expectation fit. In ZL and IT, respectively, COUNT's ii
upper-limit gaps are 34.971 and 30.272 per 1,000. Its BOTH
lower-limit excesses are 10.275 and 14.488. Individual i/e
rates also miss. BASE exactly reconstructs the earlier rates.
Word length and role are supplied, with no free generation
or adjacent-word adequacy claim.

The first owned example did not distinguish the two contexts.
Its code, data and failure remain, and a stronger invented
fixture passed before manuscript access. Producer 20.57 s
and auditor 41.48 s, below 179 MB. Maximum resample difference
4.441e-16. All exact rates agree. Two derived TRAIN passes
closed. No protected, raw, image or outside input. No physical
unit, language, meaning or certified breakthrough.
[Protocol](../experiments/E1650_PIECE_STRUCTURE_PROTOCOL.md)
and closure.
