_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1623 — Does the literal run discrepancy survive shuffling grouped units?

## Fixed data and matched references

Use the pinned E008 strict derived TRAIN conversion and saved spans
once per phase. The checksum history miss is reconciled through E008,
E1588 and E1613–22. Retain both witnesses separately and the common
441 loci with identical complete retained tails. No E1621 or E1622
payload, protected material, raw transcription, images, external

Omit the first actual word and keep every remaining lowercase ASCII
word, without a length restriction. Analyze literal i and e runs as in
E1621. The original spellings form NATIVE. In both randomized references
keep every word's literal sign multiset and its original location.
Words containing neither sign remain fixed because they cannot affect
either endpoint. GROUPED shuffles the intact reversible E008 spans in
each word. LITERAL shuffles individual codepoints in the same word.
Shuffle all pieces inside each eligible word, including its endpoints.
Pieces are labeled by position for uniform Fisher–Yates permutations.
An output need not re-encode to the chosen units under E008's priority
rules. These are conditional constructions on supplied inventories,
with no physical unit, historical copying or complete generation claim.

Use 39 independent fixed seeds per reference and full witness,
1623000 plus 1000 times witness index plus 100 times reference index
plus zero-based replicate. Traverse words in sorted locus and retained
position order. Shared tails are a separately reported subset of the
same generated cohorts. Preserve seed and complete projected spelling
hash, every original line identity, and exact group run histograms.

## Frozen comparison

Require the E1621 200-run/20-group and shared 120-run/15-group gates
for each sign, plus 100 original words in 15 groups in each cohort
whose literal multiset contains at least two target signs and one
non-target sign. Those words have a provably variable run histogram
under LITERAL. GROUPED may have immobile pieces and a fixed answer.
No subset restrictions by actual run count beyond these support checks.

Compute the same exact D=S2²−S3 from equal physical-group survival
rates for every original and reference cohort. A reference reproduces
this statistic at the declared margin when native D is within .05 of
its reference median. A strong miss requires an absolute difference
above .05 and native D outside all 39 reference outcomes. Give each
sign its own decision across both full and both shared witness cohorts.
If GROUPED is close in all and LITERAL strongly misses in all,
GROUPED_INVENTORY_SUFFICIENT_AT_MARGIN. If LITERAL is close in all,
LITERAL_INVENTORY_SUFFICIENT_AT_MARGIN. If both strongly miss in all,
BOTH_INVENTORY_REFERENCES_MISS. Otherwise unresolved or support failure.
Report all median gaps and inclusive ranks. The finite rank is descriptive,
with no population equivalence or confirmation claim.

Check exact preservation of letter bags, known grouped versus literal
separation, independent index replay and span ownership, actual gzip
JSON Lines and retention of the complete audit candidate. Expected
under a minute per phase, hard caps 180 s, 512 MiB, 16 MiB final and
4 MiB progress. Retain original failures and retire unused passes.
No parameter, seed, alphabet, source, gate or endpoint rescue.
