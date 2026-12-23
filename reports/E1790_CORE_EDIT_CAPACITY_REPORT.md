# E1790 — The tested edit laws can match grammar-core retention

## In plain language

We asked whether the middle spelling component named by Stolfi's
grammar survives unusually often when related words on different
lines differ by one edit. We compared the observed share with two
fixed reference laws, holding the edit operation and its coarse
location fixed. We counted separately the pairs where the grammar
could not identify a qualifying component in both words.

After giving each physical group equal weight, about 39.5% of
classifiable pairs kept the same component. Both reference ranges
include that rate even after removing any one group. This gives
no evidence for an extra preference to preserve the component.
The result still leaves open how the related words are produced
and what any spelling represents. The next question is whether
editing relations carry information across physical companion
pages, compared with unrelated pages in the same broad category.

## Frozen result

**COMPONENT_MIX_OPEN**, byte-identical **AUDIT_PASS**. The aligned
observations contain 1,807 preserved, 2,236 changed and 770
unresolved edit pairs. All 35 physical groups with edit pairs
contribute classifiable observations. Fit probabilities remain
separate by witness.

| Witness fit | Observed | Exact matched range | Largest gap over single-group deletions |
| --- | ---: | --- | ---: |
| ZL | .395121 | [.341878,.475192] | −.037796 |
| IT | .395121 | [.331357,.490189] | −.047756 |

The negative gaps put the observed share inside the exact hull
throughout. This is stronger than falling within the .05 tolerance.
For example, 35 of 925 classifiable interior substitutions
preserved the component. The descriptive stratum counts do not
replace the operation- and location-matched primary decision.
The test conditions on edit incidence and parse coverage. It
gives no complete generator, historical units or meaning.

Both derived E008 and authored E1494 passes in each phase are closed.
Producer 33.25 seconds and auditor 25.74 seconds, each under
132 MB. The failed invented plain-file read is preserved. Its
correction preceded native freeze. No raw, protected, or
outside source entered. [Protocol](../experiments/E1790_CORE_EDIT_CAPACITY_PROTOCOL.md)
and closure.
