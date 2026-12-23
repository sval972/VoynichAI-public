# E1385 — Immediate variant neighbors at fixed glyph junctions

Cycle 62 block 5. `UNRESOLVED`. Independent audit passed.

## Plain-language account

Earlier work found that words differing by one written character tend to
appear on the same line. We asked whether these words also tend to sit right
next to each other. We compared each actual line with all ways to rearrange
its words while keeping the first and last words fixed and preserving the
length and the opening and ending glyph at each position.

Neither transcription showed a clear extra preference for immediate neighbors.
The estimates were small and slightly negative when each manuscript group had
equal weight. Their uncertainty includes zero and extends just beyond the
threshold for declaring the residual small. Only 15 ZL and 27 IT lines had
allowed rearrangements that changed the number of neighboring variants. This
test limits what the same-line clustering can tell us about immediate reuse.
The next cycle review should park this family of ordering tests and look for
evidence that separates broader production or reading hypotheses.

## Frozen evidence

The eligibility, grouped slot boundaries, and candidate count cap come from
E1264. The substitution predicate uses literal EVA codepoints after rejoining
the grouped units. Adjacent comparisons start at the second word. Every tail
adjacency on a mutable line enters the denominator, including adjacencies
whose substitution status stays fixed. Rates are per 1,000 tail adjacencies.

| Measure | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Admitted lines | 670 | 1,467 |
| Mutable lines / physical groups | 145 / 25 | 324 / 35 |
| Lines with varying substitution count / groups | 15 / 10 | 27 / 11 |
| Tail adjacencies on mutable lines | 1,148 | 2,724 |
| Equal-group residual [range] | -0.669802 [-6.191169, 3.099682] | -1.966602 [-5.614832, 0.346720] |
| Pooled residual | +1.016260 | +0.183554 |

Both support gates passed and neither view had a capped line. Both upper
endpoints are below the registered positive practical margin of five. The
lower endpoints fall below minus five, so the registered two-sided small
residual criterion fails. The pooled sign differs because the primary
estimate weights physical groups equally. No attraction or avoidance passed
the joint rule. This conditional comparison supplies each line's words and
some properties of its ordering. A mechanism could use information supplied
by those controls. The result falls short of an intermediate breakthrough.

## Verification and closure

The producer used direct multiset placement and literal mismatch counts.
The auditor used Cartesian bin arrangements and checked the suffix after
the first mismatch. Both matched the exact count histograms, line identities,
and group summaries within tolerance. All 2,257 identities are accounted for,
including 120 excluded records. Four SHA-bound TRAIN passes are closed under
freeze `2a8e69b237`.
