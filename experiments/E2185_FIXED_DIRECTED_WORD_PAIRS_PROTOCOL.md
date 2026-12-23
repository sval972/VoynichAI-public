# E2185. Interrupted word families at exact directed complete-word pair counts

## Exact inputs and filtration

Use one producer and one auditor pass on strict derived E008
TRAIN at `results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
All original noninitial E1711 roles, literal page and indexed
slot order, distinct original witnesses and physical groups.
No alternative boundary projection, older numeric result
payload or other corpus, raw, image, external or protected data.
[Source history and alternatives](20261118_E2185_CANDIDATE_DECISION.md).

Use all original consecutive three-slot windows. Outer words
return to the same typed length and q/y edge shape with the
middle shape different. Predeclare four disjoint categories
for a join: no shape return, a shape return farther than one
typed sign, a distinct one-sign spelling return, and an exact
spelling return. Primary UNION is exact plus distinct one-sign,
with EXACT, DISTINCT_ONE and SHAPE as companions. Every panel
uses all windows. Reproduce 4,514/12,121 windows, 44/129 exact,
64/170 distinct one-sign and 315/936 shape returns on original
witnesses. The definition excludes length-changing edits.

## Matched conditional reference

Use the complete-passage conditional comparison from E2184,
with each **literal complete word** in turn as the fixed
middle state rather than each shape. Prefix through the first
visit and suffix from the last visit stay fixed. Exchange the
order of labeled complete passages between consecutive visits
to that exact spelling. Segments never leave their original
literal page or original role tape. This preserves every
directed adjacent pair of full spellings and whole-tape first
and last words. Each stationary first-order law on complete
words within a page and role therefore gives equal probability
to every allowed arrangement, conditional on its passage bag
and fixed prefix/suffix. Such a law can have arbitrary
page-specific and role-specific word transition preferences.

At each visit derive the exact local join distribution from
the pair of candidate ends. The first or last joins can have a
fixed neighbor. For a common dynamic pool exclude selecting
the same labeled passage twice. Preserve categories and exact
integer multiplicities in the output. The auditor enumerates
ordered permissible labels independently of compressed counting.
All windows retain their original physical group denominator.
Passages can move across original line locations. There is no
independent-join inference or universal shuffle across pivots.
Expected group counts add over separate middle-word orbits.
Position and changing word preferences within a role stay open.

## Frozen inference and end conditions

Equal physical-group mean per original window, 2,000 fixed
resamples, .002 per-window point and every-deletion margin.
Support triples are original windows, nondegenerate join
probabilities, informative physical groups. UNION and SHAPE
require (1000,65,15). EXACT and DISTINCT_ONE require (1000,40,12).
A positive, negative or equivalence conclusion requires the
corresponding UNION classification in both witnesses.
Companions do not rescue this decision. Related adaptive TRAIN
readings and finite support constrain generalization.
This is a conditional motif test without complete forecasts,
language or semantics. A pure homogeneous first-order law is
challenged only if the registered moment fails.

Before actual access independently enumerate whole rearrangements
on all four-word-alphabet length-three-to-six invented tapes,
verify exact pair multiplicity, and check both complete
original-role phase paths with a planted main excess. Rebuild
emitted statistics, closure and digests independently. Run the
84 shared correctness checks. Local expected under two minutes.
Cap 240 seconds and 768 MiB per phase, 8 MiB decoded output
each and 32 MiB package, group checkpoints, no repeat actual
pass or reinterpretation of caps as a scientific failure.
Any insufficient primary support closes the approach without
changing the exact comparison. Verify with
`python -B -m results.E2185.preparation.verify_outputs`.
