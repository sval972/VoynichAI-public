# G–I · Which part of a field does a size describe?

**The saved dimensions cannot certify the margins.** Among the edge models that can reproduce each size without a final enlargement, 70 of 79 entries admit several different fields. Even a unique local candidate would depend on unverified assumptions. No single edge model works throughout.

## G · Conditional limits

The three extent-only methods provide no origin. For the other five assume the original zero origin, no clipping, padding or offset change, and a field-preserving final resize. For one requested axis [a,b), use [d·R₁(a/d),d·R₂(b/d)) in original grid units. Edge F/C/N use identical rounding on both ends. Outward uses floor then ceiling, inward the reverse. Exclude empty results (none among the 79). Check final size from the intermediate extents separately, using each of the three final roundings. Automatic d duplicates four here.

For modeled [i,j), missing lengths on opposite edges are max(0,min(i,b)−a) and max(0,b−max(j,a)). Swap modeled and requested intervals for added lengths. Multiply intersection lengths across axes to get overlap. Express loss as the fraction of requested area missed and excess as the fraction of modeled area outside the request. These have different denominators. Neither offsets the other.

|Include enlarged cases|Require matching height locally|Largest missing strip L/R/T/B|Largest added strip L/R/T/B|Max loss|Max excess|Entries with multiple fields|
|---|---|---|---|---:|---:|---:|
|No|No|3/3/3/3|3/3/3/3|4337/1104713|1451/371840|79|
|No|Yes|3/3/3/3|3/3/3/3|4337/1104713|1451/371840|70|
|Yes|No|31/29/7/31|31/30/29/31|6719/185919|17257/445120|79|
|Yes|Yes|27/29/7/31|31/30/29/31|40214/1790335|29995/876544|79|

These are separate extrema in source grid units and exact fractions. They need not occur together. Full envelopes give the minimum and maximum across records of their individual lower and upper endpoints, maximum within-record spread and number with nonzero spread. Matching dimensions permit 1–10 possible fields without enlargement (48 of 56 geometries have more than one), 3–17 with it (all 56). For every entry at least one locally matching model covers the entire request. That does not ensure an exact field, since some have positive minimum added area. The intersection of globally fitting policies is empty by [A–D](GRID.md), so no global envelope exists. There is no bound on actual location error from a size alone.

**Invented check.** Request [1,9)², factor two. Rounding both edges down gives [0,8)², both up gives [2,10)². Each size is exactly right, with opposite shifts. Each retains 49/64 of the request and adds 15/64 of its own area. Conversely [0,8)² can go from an 8×8 grid to a 4×4 partition without changing its field. Independent enumeration counted integer cells in small grids with partial overlaps, inward collapse, divisibility, translations by whole blocks and swapped axes.

## H · Sample-center conventions under a preserved field

Assume an original axis [0,M) with sample centers ½ through M−½. Let N denote output samples and i=0,…,N−1. Coordinates below are relative to this origin in source sample units. A uniform cell partition places centers at (i+½)M/N. Aligning first and last centers places them at ½+i(M−1)/(N−1). Only the first model assumes uniform cells covering the field out to its edges. Center alignment specifies no outer filter support.

Spacing changes by (M−N)/(N(N−1)). The linear position difference reverses sign at the middle, so its maximum magnitude is |M−N|/(2N). For N=1 two different endpoints cannot both be aligned. The partition places its sole center at M/2. If M=1 and N>1, aligning the same two endpoints collapses the grid. Identity gives zero difference and enlargement reverses the sign.

|Maximum absolute quantity over all archived dimensions|Source samples|Output samples|
|---|---:|---:|
|Horizontal center shift|2.604167|0.419463|
|Vertical center shift|2.601463|0.419393|
|Horizontal pitch change|0.014508|0.002337|
|Vertical pitch change|0.009529|0.001536|
|Horizontal minus vertical pitch, partition|0.022464|0.003797|
|Horizontal minus vertical pitch, centers aligned|0.017373|0.002936|
|Change in that signed pitch contrast|0.005223|0.000955|

Convert an axis using its partition pitch M/N. For a difference already expressed in common source units divide by the smaller partition pitch to give the larger equivalent output magnitude. Comparing normalized pitches separately instead gives max |u/x−v/y| ≈ 0.0009523 for aligned pitches u,v and partition pitches x,y. These are index conventions with no physical calibration. Exact results include all reported widths and heights. Direct rational grids checked every successive difference and the largest center separation, also on all 169 pairs of sizes 1…13.

## I · Identifiability on an invented canvas

Take the same nominal request [0,200) and same output canvas [0,100). At output center t the reference map is 2t. A different origin gives 2t+3. Aligning extreme centers gives ½+(t−½)199/99. A padded export fills only [10,90), mapped by 2.5(t−10), with no source correspondence outside. All four share the size record. At t=50 the reference, aligned and padded versions even agree. A changed origin need not be flagged by metadata about nominal extent.

With affine coordinate maps and unknown slope and offset on each axis, one reference fixes only one linear combination. Two distinct accurate correspondences per axis determine slope and intercept on the modeled support. Coincident ones add nothing. Even two interior references cannot establish where padding starts. A support rectangle can distinguish fill from padding, but cannot by itself establish registration, sample convention or filter footprint.

Let the two output references a<b have source-coordinate errors bounded by ε. For t=(x−a)/(b−a), linear interpolation transfers at most ε(|1−t|+|t|), equal to ε inside and ε(1+2·distance(x,[a,b])/(b−a)) outside. Equal endpoint errors attain the interior bound. Opposing errors attain the exterior bound. With ε=1 and domain [0,100], endpoint landmarks bound error by 1, landmarks 25 and 75 by 2, and 49 and 51 by 50. The bound needs an affine map and exact reference abscissas. The increasing map 2x+x(100−x)/500 agrees with the reference at both ends but differs by 5 at the middle. Exact endpoints alone cannot rule this out.

**Missing records.** Actual reduction level, integer edge choices and effective source region would separate size rounding from clipping. A destination support rectangle and padding convention would document placement. Sample-origin convention, transform and resampling footprint would specify locations and support. Evidence of registration and distortion limits would be needed to translate these records into accuracy guarantees. No such facts are inferred or sought from the supplied dimensions.

[Implementation and independent fixtures](../../tools/archive_fields.py). Run `python -I -B -S tools/archive_fields.py check` offline, or `test` for inventions only.
