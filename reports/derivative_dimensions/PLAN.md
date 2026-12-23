_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Integer resizing of the 79 archived requests · 23 December 2026


## Gate

Use exactly the working-tree bytes of the following published files pinned against dd10ded141. Reject links, duplicate fields, digest or ownership mismatches. Check all digests before any parsing. Skip unapproved values. No old code execution, source manifest, asset paths, files, requests or outcomes.

|File|SHA-256|
|---|---|
|literature/notes/flower_palette_sources_2026-11-26.json|47633d1c98a518c3de34f976e332ad376f5ab8d21da2553311f6ccdb130e8f49|
|reports/blue/denominators.json|2a8b1a7ac69bfdd29636382f2b1a5662d0f2b008571b26a76448d244e9e1ff53|


## Fixed grid

For a nonnegative integer n and positive divisor d let F, C, N give floor, ceiling and nearest (ties upward) of n/d. Treat intervals as half-open. Apply the same convention on both axes (a,b) = (x,w) or (y,h).

* Extent only, R(b/d) for R in F,C,N.
* Difference of edges, R((a+b)/d) minus R(a/d) for R in F,C,N.
* Outward, C((a+b)/d) minus F(a/d). Inward, F((a+b)/d) minus C(a/d).

Use each fixed d in {1,2,4,8,16,32} on every request. Separately use one automatic policy, the largest d in that set satisfying w ≥ 360d, using original w. Keep fixed levels even if final resizing would enlarge, and flag such use. Reject nonpositive extents. For resulting dimensions W,V predict R(360V/W) using each of F,C,N regardless of input rounding. The 144 fixed and 24 automatic specifications include duplicates. No further rules, fitting, selection by file or relaxation.

Report per specification the signed histogram H minus prediction, exact count, signed sum, total absolute error and maximum absolute error. Distinguish identical predictions from tied totals. A complete match establishes compatibility on this finite list alone. A miss rules out only that exact universal convention. Check against independent rational arithmetic and invented fixtures. No conclusion about actual software, image extent, pixels, physical dimensions or the earlier study.
