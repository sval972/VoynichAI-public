# E2445 | How much does the comparison depend on the editions and selection?

22 December 2026 · Independent checks B–D for the [closed inventory](../E2445_EXCLUSIVE_DIVISIONS_DECISION.md). The result applies to the 1,288 matched rows. The evidence does not establish who changed a division or what the excluded rows would have shown. These checks use documentation, invented rows and published counts only.

## B · What survives conversion?

|Step|Evidence|Limit|
|---|---|---|
|Earlier readings|IT 2a (EvaT, 2 February 2023) descends from Takahashi's 1999 work via the Landini–Stolfi interlinear. The inventory also records June 2025 maintenance. ZL 3b (Eva-, 13 May 2025) expands and revises Zandbergen's part of the LZ/EVMT collaboration with Landini.|IT differs from today's TT. Publication and maintenance dates do not date individual decisions. A shared intermediate convention could survive both histories.|
|Conversion and revision|René Zandbergen converted IT and worked on ZL. Both releases use IVTFF 2.0. Revisions and corrections can affect which loci survive and which markings are representable.|A common contributor and format make shared normalization possible. We have no evidence that a particular space was copied. Neither the later IVTFF guidance nor publication order establishes that.|
|Local processing|A common parser joins electronic continuations, removes layout whitespace and exposes explicit division and paragraph conventions. The same quality rules and whole-string test then select both editions.|Shared machinery can hide a common defect. Equal strings and nominal addresses leave physical co-location unresolved.|

Sources already logged in the source inventory (IT and ZL entries), [corpus notes](../../literature/notes/corpus_sources.md), [record history](../paragraph_distance/provenance.md), [lineage audit](../trace_separation/LINEAGE.md) and [IVTFF version and parser audit](../length_stock/WX.md). No new source or alternate edition was read.

**Parser check.** On 11 invented changes per alphabet, layout whitespace and slash wrapping left the cleaned reading unchanged. A period was definite, a comma uncertain. A leading opening marker passed, while an internal one set the start flag but failed placement. An inline comment vanished from the rendered string but vetoed admission. A question mark, alternative, placeholder and interruption all failed. A plain added letter survived strict quality but changed the full string. Two identical insertions could survive the equality check. The two versions behaved alike on these fixtures. This tests the [local parser](../../src/corpus/ivtff.py) and quality checks, without establishing the editors' original handling.

To distinguish addition from omission one would need an independently aligned, dated predecessor for each lineage and a trace of conversion and revision at the same site, including authorship, original sign offsets and how doubt was encoded. A documented transition would identify a change in an edition. It still would not settle the physical interpretation.

## C · Index errors and one-cut sensitivity

The first invented row repeats a three-letter unit five times, with cuts after letters 3, 6, 9 and 12. Vary the second row. The deliberately naive method compares equal numerical indices through the longer row, treating beyond-end positions as blank. Counts below are consequences of **that defective comparison** for unequal rows.

|Change|Letters equal|Common|Exclusive|Links, all forced here|Unpaired|
|---|---|---:|---:|---:|---:|
|None|yes|4|0|0|0|
|Drop first letter|no|0|8|4 left|0|
|Insert first letter|no|0|8|4 right|0|
|Duplicate first unit without a new cut|no|3|2|0|2|
|Duplicate as a separate word|no|4|1|0|1|
|Subtract one from second edition's indices|yes|0|8|4 left|0|
|Subtract one on both sides|yes|4|0|0|0|

Correct whole-string eligibility excludes all four unequal rows. The one-sided numbering error survives equality. Moving both origins together conceals the mistake on this fixture. This is why directions use the same count of preceding letters in both readings and why an exact common cut remains a barrier.

**Sharp bound with letters fixed.** A single bit flip in one edition changes an exclusive site to a barrier (common or neither), or the reverse. Consider the removal direction and let n be the size of the affected maximal alternating chain of exclusive sites. Other chains are unchanged. Removing one vertex leaves chains of lengths a and b with a+b=n−1, including empty chains. A chain of length j has floor(j/2) maximum links. For even j the endpoint forces its neighbor and induction gives a unique perfect matching. For odd j leaving either endpoint unmatched gives two disjoint maximizing edge sets, so no link is forced.

* The loss of maximum links is floor(n/2)−floor(a/2)−floor(b/2). It is one for even n or two odd pieces, otherwise zero. Thus one edit changes L by at most one, tightly for n≥2. Exclusive count changes by one and the unpaired count changes by one in absolute value.
* For even n, one surviving piece has even length e. Its e/2 forced links are a subset of the original ones. The loss is (n−e)/2. For odd n, two odd pieces force nothing, whereas two even pieces gain (n−1)/2 forced links. Thus both the absolute change in the forced count and the size of the symmetric difference of forced sets are bounded by floor(n/2), at most floor(M/2) for M internal offsets. Removing an endpoint of a fully alternating row attains that bound. Addition reverses the calculation.
* For example, replacing the first exclusive site by a blank in ABABAB reduces maximum links from three to two, yet all three forced links disappear. Doing so in ABABA preserves the maximum of two and forces both remaining links. A local edit changes which end can be left free along the entire chain.

Checks cover every four-state row through seven offsets and each one-bit edit up to reversal, including common barriers. The two maxima at seven offsets were one and three.

## D · How selection limits the denominator

The U aggregate covers 1,288 of 2,979 ordinary addresses (43.24%). First recorded failures are mutually exclusive. Later criteria may also fail. The observed endpoint is **any division disagreement on a verified common string**. Its prevalence is 74/749 on strict rows and 154–613 of 1,288 with doubt. There is no full-population rate defined by these records.

For sensitivity only, suppose each added address instead had two eligible readings at a verified common string, leaving admitted rows unchanged. With m such replacements and no other assumption, sharp limits are 154/(1,288+m) and (613+m)/(1,288+m). This cumulative illustration does not align unequal strings.

|Panel plus hypothetical replacements|Addresses|Possible percentage|Evidence needed before inclusion|
|---|---:|---:|---|
|Admitted|1,288|11.957–47.593|Resolution of doubtful marks|
|Add 121 missing metadata|1,409|10.930–52.094|Verified stratum and remaining eligibility|
|Then 1,046 quality losses|2,455|6.273–72.505|Verified complete ordinary records, resolved breaks and ambiguous content|
|Then one missing IT partner|2,456|6.270–72.516|Provenance of both readings at that address|
|Then 523 unequal strings|2,979|5.170–77.341|Independent common transcription evidence or a different, explicitly defined alignment question|

For the 1,691 replacements together, assuming none discordant yields 5.170–20.577%, all discordant 61.934–77.341%, at most half 5.170–48.943%, at least half 33.568–77.341%. Ignoring even the partial information on the 539 uncertain rows gives 74/2,979 to 2,304/2,979 from strict evidence alone. Assuming the included rate transports to omitted addresses would preserve the included range in expectation only. Quality selection and unequal lengths give no such guarantee.

For any separate class of mᵢ replacements with assumed proportion in [aᵢ,bᵢ], add ceil(aᵢ mᵢ) to the lower observed count and floor(bᵢ mᵢ) to the upper, then divide by the expanded size. Empty integer intervals are infeasible. Bounds are attained by the corresponding observed completion and assigning that many discordant replacements in each class. Exhaustive invented binary tables with one to three observed and one to six replacement rows verify both endpoints. None of these assumptions identifies an excluded row's answer.

## Verification and restart

[Code](../../tools/cut_adverse.py) · Exact fractions and fixtures. The first invented-table export could not serialize rational percentages. The saved version converts only the rounded displays to floats and preserves exact fractions as strings. Read-only checks from the repository root follow. The measurement is spent. There is no pending review or second attempt.

```
python -I -B -S tools/cut_tables.py verify
python -I -B -S tools/cut_adverse.py check
```
