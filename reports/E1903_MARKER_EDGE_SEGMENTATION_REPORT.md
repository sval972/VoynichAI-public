# E1903 - Sign identities beyond q and y improve recovery of recorded spaces

## In plain language

A model trained on Voynich lines can use the signs on either
side of a possible word break. We asked how much of this cue
comes from just two well-studied signs, q and y. One model
distinguished q, y, and all other signs as a single category.
Another also distinguished the identities within that other
category. The same continuous strings, fitting lines, and
candidate breaks were used throughout.

Knowing which other sign was present made a large difference.
On held lines it raised exact recovery by about 29 percentage
points in ZL and 21 in IT over the category-only model. The
q/y categories also helped when added to the other signs.
The edge cue is spread beyond those two characters.
The next test will check how much of this kind of cue appears
in a known historical text with independently recorded words.

## Frozen evidence

Support passes for all 682 ZL and 1,575 IT lines in 43 and 45
physical groups. Geometry, WIDTH, and FULL reproduce the
corresponding E1900 group scores and counts exactly.
The q, y and other grouping uses category probabilities from
the same marginal grid. Conditional probabilities within
the other category give the additional identity term.

| Model | ZL bits per original word | IT bits per original word | ZL exact lines | IT exact lines |
|---|---:|---:|---:|---:|
| WIDTH | -2.39237 | -2.47312 | .01613 | .00529 |
| MARK | -1.70184 | -1.86198 | .05714 | .02933 |
| DETAIL | -1.11222 | -1.16994 | .17142 | .11660 |
| FULL | -.74719 | -.87621 | .34297 | .23513 |

| Comparison | ZL score gain [interval] | IT score gain [interval] |
|---|---:|---:|
| FULL minus MARK | +.95466 [.87619,1.03810] | +.98578 [.91211,1.06116] |
| DETAIL minus WIDTH | +1.28014 [1.19906,1.35784] | +1.30318 [1.23762,1.36873] |
| FULL minus DETAIL | +.36504 [.28652,.44788] | +.29373 [.21397,.37512] |
| MARK minus WIDTH | +.69052 [.58439,.80297] | +.61114 [.50978,.70787] |

FULL minus MARK exact recovery gains are .28583 [.23311,.33907]
and .20580 [.16843,.24523]. The main score and exact gains clear
their frozen margins in both groups of readings and after all
deletions. Physical groups receive equal weight. DETAIL also
passes its score screen against WIDTH. The marker-sufficient
hypothesis misses, and the joint outcome is
**MARKER_EDGE_SEGMENTATION_DETAIL_ADDS**.

The two components add in log odds at any proposed break.
Gains in complete partition log probability need not add because
the posterior is separately normalized for each model. The 18
ZL and 30 IT lines with neither sign are below the diagnostic
support gate. The primary matched comparison concerns all held
lines, including those with q or y. It provides no physical or
linguistic identity for any character or original word break.

## Audit and closure

Independent AUDIT_PASS with maximum difference 8.88e-16.
Producer 79.6 seconds and auditor 83.1, both below 96 MiB.
Exact journals, outputs and E1900 geometry and baselines
verified. Both TRAIN passes closed. No protected input or
natural disputed spaces were scored.
[Protocol](../experiments/E1903_MARKER_EDGE_SEGMENTATION_PROTOCOL.md)
and closure.
