# E2184. Shape returns remain unresolved given every neighboring shape pair

## Plain-language summary

We tested whether a word shape returns unusually often after
one different shape. A shape records length and whether the
word begins with q or ends with y. On each page and within
each original word role, we rearranged the complete passages
between visits to a shape. That preserves every ordered pair
of neighboring shapes. A model that chooses the next shape
from the current one gives those rearrangements equal weight.

Neither transcription showed a clear excess or depletion
across all windows. A stricter comparison also held the
original word indices and line-crossing pattern fixed. In IT
the discrepancy stayed inside the decision margin. In ZL it
left too few arrangements that could change the result.
Exact and one-sign spelling returns remain a separate result.
Next test those spellings while supplying every directed
neighbor pair of complete recorded words.

## Frozen evidence

Each primary window lies on an original three-slot same-role
page path. For each possible middle shape, the fixed prefix,
suffix and complete passages preserve every directed adjacent
pair and tape endpoints. GEOMETRY further holds each edge's
index pair and crossing status. ALL and GEOMETRY use all
original windows. GEOMETRY_WITHIN_LINE uses the original
same-line windows and the same geometry reference.

| View and panel | Windows | Observed | Expected | Informative / groups | Excess per 1,000 [range] |
| --- | ---: | ---: | ---: | ---: | --- |
| ZL all | 4,514 | 315 | 324.169 | 1,871 / 23 | +1.142 [−2.624, 5.166], open |
| IT all | 12,121 | 936 | 915.984 | 7,768 / 41 | +2.515 [−1.815, 7.117], open |
| ZL geometry | 4,514 | 315 | 315.833 | 12 / 9 | Unassessable |
| IT geometry | 12,121 | 936 | 942.167 | 121 / 19 | −0.542 [−1.179, −0.006], equivalent |
| ZL geometry within line | 2,368 | 161 | 160.833 | 8 / 7 | Unassessable |
| IT geometry within line | 6,533 | 507 | 509.083 | 76 / 14 | −0.225 [−0.667, 0.216], equivalent |

The raw census columns and group-weighted mean can have
different signs. IT ALL's least favorable group deletion
is +1.310, below the 2 per 1,000 margin. A strict geometry
equivalence is specific to the attainable changes and the
full-window denominator. The open primary comparison neither
establishes first-order sufficiency nor overturns E2170/2172.
Those compare the recorded spellings inside actual observed
shape paths to an off-fold spelling law.

Earlier [E1398](E1398_WORD_LENGTH_RETURN_REPORT.md) tested
literal-line width returns using all allowable length orders
at fixed directed length pairs. Results stayed unresolved in
both width conventions. [E1399](E1399_CONDITIONAL_LENGTH_ORDER_REPORT.md)
left fitted length-only order unresolved at the same controls.
Those earlier tests were located after freezing E2184. E2184
conditions on full width and marker shapes in original same-role
page paths and explicitly fixes the complete passages between
visits. The related E2146 test preserved directed sign pairs
in spliced spellings rather than shape transitions across words.

## Verification and closure

Classify OPEN_OR_MIXED. Both precise strict E008 passes
close. Exact probability calculation by count products and
independent labeled pairs yields byte-identical files.
Independent result checks reconstructed the geometry rosters,
support, expectations and group ranges. Producer and auditor
ran in 3.763 and 5.625 seconds. No protected data entered.
No certified intermediate breakthrough or established reading.

[Protocol](../experiments/E2184_FIXED_DIRECTED_SHAPE_PAIRS_PROTOCOL.md) ·
Closure
