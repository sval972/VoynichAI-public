# E1902 - Can edge-sign segmentation transfer between transcriptions?

## Decision

E1900 shows that signs facing a proposed break predict recorded
editorial cuts. The witnesses do not cover exactly the same
lines. Differences in score between their separate models
could reflect fitting coverage, or the recorded characters and
breaks themselves. Fit both edge laws on the same manuscript
loci, retaining each transcription's words. Test the same
agreed held-out strings and partitions. This distinguishes
shared predictive information from a strong dependence on the
choice of fitting transcription within this agreed cohort.

## Scope and matched comparison

One producer and one auditor pass of the exact E008 derived
TRAIN archive, SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
Bounded source history returns UNKNOWN. Reconcile with E008,
E1876, E1893, E1900 and E1901. All earlier passes stay closed.
No image, protected, historical, outside, raw or repeat access.
Keep ZL and IT separately; the read-only common-locus join
requires identical page, physical group and fold. Nonmatching
loci and lines with differing characters or cuts are counted.
Only exact word-by-word agreement is tested. Natural disputed
lines have no query scores.

For each held fold use the same common fitting loci outside the
held physical groups. Retain differing recorded fitting readings
separately. Use one alphabet from the union of the two fitting
stocks and a shared unknown sign. Use a shared width prior and
continuation fit from both versions of these same lines,
with equal weight per source reading. Use the same positive
role-specific width smoothing and three-word minimum as E1900.
Fit E1876 edge-sign odds independently from each matched
fitting transcription, using its own noninitial counts and
original loci. WIDTH sees just the common width and continuation
weights. ZL_EDGE and IT_EDGE use the same scoring rule with the
respective fitted edge odds. All three models receive only
the continuous string and common minimum of three words.

Use exact E1900 normalization of complete partitions, top
partition recovery and cut marginals. The held word count,
widths, and opening cut are hidden. No model parameter is
tuned using held labels.

## Frozen gates and resources

Require at least 25 held groups and 150 agreed lines, and at
least 500 paired edge opportunities for both fits in every
fold. Give physical groups equal weight. Use 2,000 group
draws, all single-group deletions and seed 1902000 plus
fixed contrast offsets. Both edge laws must beat WIDTH by
more than .025 bits per original word and 2.5 percentage
points exact recovery at the point and every deletion, with
positive intervals. Call the cue portable when those conditions
hold and the entire paired score and recovery intervals,
point differences and deletions lie within .025 bits per word
and .03 exact-recovery proportion respectively. Otherwise
report separate information and unresolved equivalence. Include
cut precision, recall and Brier error without a second gate.

The domain is the exact agreed held cohort and the matched
fitting inventory. Agreement and predictability in transcriptions
of one manuscript cannot authenticate a physical space.
No inference about which witness is right on disputed lines.

Verify exact cohort matching, exclusion of differing breaks,
the partition oracle and equivalent identical fits. Complete
both full-size invented phases before native intake. Expect
under 150 seconds per phase, hard 300 seconds, 512 MiB and
16 MiB. Checkpoint each fold and preserve initial failures.
