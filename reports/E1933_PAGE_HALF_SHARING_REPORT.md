# E1933 - Fitted page-half sharing leaves exact repetition underpredicted

## In plain language

The previous test gave the model the word pieces actually
seen on each page. Here we withheld those pieces. Every
model received just the word lengths, their positions and
the two midpoint signs. We compared separate lines, shared
word-part probabilities on a page, and a version that could
share fragments across different positions in the line. They
give each single word the same predicted probabilities. What
changes is whether words on different lines can repeat
together. Sharing helped some comparisons. None of the
fixed models reproduced the manuscript's repetition rates.

The mathematically strongest possible sharing of the tested
common part comes closer on matches between word positions.
The next question is whether any single sharing strength
could match that rate and the rate within the same position.

## Frozen score and recurrence

Compatible pair targets have the same two midpoint signs
and word width. The log scores concern exact equality.
Both views pass support with 6,957/38,969 variable same-role
and 2,007/10,640 variable cross-role opportunities.

| Difference, bits per compatible pair | ZL EVA | IT EVA |
|---|---:|---:|
| PAGE_ROLE over LINE, same-role | +.00903 [−.00140,.01990] | +.01137 [.00450,.01883] |
| PAGE_COMMON over PAGE_ROLE, cross-role | +.01127 [.00434,.02010] | +.00396 [.00112,.00678] |

Each contrast clears its frozen conjunction in one witness.
The ZL same-role range crosses zero. The IT cross-role
point and deletions miss .005.

| Panel and view | Observed | LINE | PAGE_ROLE | PAGE_COMMON | Common ceiling |
|---|---:|---:|---:|---:|---:|
| All, ZL | 7.476 | 5.607 | 6.033 | 5.711 | 8.179 |
| All, IT | 7.555 | 5.845 | 6.263 | 5.953 | 8.423 |
| Same role, ZL | 9.462 | 7.755 | 8.561 | 7.894 | 11.110 |
| Same role, IT | 9.338 | 7.711 | 8.447 | 7.863 | 11.331 |
| Cross role, ZL | 5.051 | 3.005 | 3.005 | 3.068 | 4.711 |
| Cross role, IT | 4.876 | 3.297 | 3.297 | 3.354 | 4.646 |

Rates per thousand all eligible cross-line pairs on the
same literal page. All models miss the joint calibration.
At the ceiling, cross-role shortfalls are +.340
[−.700,1.400] and +.230 [−.582,1.105]. Thus the specified
common-part family was not ruled out by cross-role capacity
alone. Overall frozen outcome PAGE_HALF_SHARING_OPEN.
The ceiling exceeded the same-role rate at the point, with
the joint simultaneous capacity at an intermediate strength
unknown. Checking that capacity using the archived rate
moments would use no new manuscript payload and would not
promote a post hoc parameter to a predictive fit.

## Verification and limitations

Freeze da5f23e399b829286949cfc948e87d8da418f7d0.
All group and literal-page observed counts match E1932.
Separate counters and rational latent moment audit agree
within 9.10e−13. Both full invented phases recover the
planted sharing direction. The deliberately saturated
fixture also exceeds the shared-base family's ceiling.
Native phases took 2.51 and 4.06 seconds under 98 MiB.
Both exact E008 derived TRAIN passes closed. No protected,
raw, original image, external or other-witness access.

Conditioning supplies layout, role, cuts, word widths
and midpoint signs. The pair scores overlap and cannot
be treated as a page likelihood. The records use reused
TRAIN, paired witness transcriptions and fixed-fit group
intervals. The test identifies no historical cause or
word identity. Below the certified intermediate-breakthrough
standard.
[Protocol](../experiments/E1933_PAGE_HALF_SHARING_PROTOCOL.md) |
Closure.
