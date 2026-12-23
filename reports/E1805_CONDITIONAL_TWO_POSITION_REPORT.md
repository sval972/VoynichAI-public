# E1805 — Two-position differences give no joint manuscript decision

## In plain language

We compared pairs of same-length words on different lines.
We kept only pairs that differ in at least two positions.
An exact copy or single edit cannot contribute such a
pair. The models we tested therefore give the same
prediction for the fraction with exactly two differences.

The manuscript fraction was 11.0%, compared with 7.3%
predicted. The gap survived removing any one group, but
the uncertainty range from resampling groups crossed zero.
The historical facsimile met the excess criterion. The
diplomatic version had a similar point gap and narrowly
missed the required margin when one page was removed.
We have no firm manuscript-specific result.

Next test a different implication of shared page vocabulary.
For two particular related spellings, the same spelling
must be drawn at least as often as opposite spellings
under the specified shared law. Choose the spelling
pairs from other TRAIN groups before scoring them.

## Frozen evidence

**NATIVE_OPEN_HISTORICAL_MIXED**, **AUDIT_PASS**.
All four support gates pass. Rates weight physical groups
equally. Differences and intervals below are proportions.

| Reading | Groups | Eligible pairs | Exactly two | Observed | Predicted | Gap and group range |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| ZL EVA | 35 | 12,553 | 1,484 | .110047 | .072554 | +.037493 [−.004194,+.083484] |
| IT EVA | 35 | 12,553 | 1,484 | .110047 | .072554 | +.037493 [−.002486,+.085563] |
| Historical facsimile | 123 | 99,616 | 1,176 | .012516 | .006702 | +.005814 [+.004252,+.007938] |
| Historical diplomatic | 123 | 87,878 | 1,049 | .012906 | .007051 | +.005855 [+.003928,+.008538] |

The native deletion range is [.024860,.041380]. The
historical lower deletion endpoints are .005086 in the
facsimile and .004790 in the diplomatic reading against
the frozen .005 margin. The exact native alignment gives
the same observed words and fitted marginal in the two
rows. Only the preassigned bootstrap seeds differ.

The comparison supplies equal length, known spelling,
paired page selection and the count of eligible pairs.
It concerns literal codepoint positions and one historical
edition in two forms. It does not establish a physical
alphabet, cause or meaning.

Freeze `7c474cefdd0d0ed0e344aa59bad1386765cc722a`.
Four exact E008 derived TRAIN and E013 paired historical
passes closed. Producer 14.05 s, auditor 16.09 s, under
293 MB, maximum audit delta 1.73e−18.
[Protocol](../experiments/E1805_CONDITIONAL_TWO_POSITION_PROTOCOL.md)
and closure.
