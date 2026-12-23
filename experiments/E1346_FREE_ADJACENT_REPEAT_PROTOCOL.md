# E1346 — Immediate repeats in the sealed free-generation cohorts

4 November 2026. Cycle 55 block 1. Freeze before new input passes.

E1126 found too few matches between lines from both RESET and
CONTINUOUS. E1334 found too few immediate repeats with recorded
lengths supplied. E1335 gave the reference the recorded inventory,
which closed the pooled gap but left the group-weighted allocation
question unresolved. We test immediate repeats in the existing E1126
cohorts, using lines whose glyphs, cuts, length and word count were
all originally generated. Neither the generator nor its selection is
changed. This is a new endpoint on sealed outputs, not a new fit or
an independent confirmation of E1126.

Use all 39 retained cohorts, both models and both readings, all
original folds and line/group opportunities. Read only the last
accepted line of each saved attempt sequence as a scored string.
Verify that preceding attempts are ineligible, and keep their
counts. Verify original indices, group, fold, page and locus against
the two unchanged E1165 TRAIN frames. No model engine, seed replay
or E1122 reopening. Use both readings separately. Omit the first
word from every actual and generated line before measuring repeats.
This isolates the tail without giving the generator the first word.

For each remaining adjacent pair record exact equality. Compute the
expected count under uniform shuffling of that line's word occurrences
within each exact length, leaving every slot length fixed. For a
length bucket of n words, the probability of an exact match at two
adjacent slots of that length is sum c(c−1)/(n(n−1)), with c the count
of a spelling. Unequal lengths contribute zero. This reference
uses each generated line's own inventory and each actual line's
own inventory. Compute three endpoints in each physical group,
dividing by all tail adjacent pairs including unequal lengths.
They are the observed repeat rate, inventory-expected rate, and
observed minus expected allocation residual. Average group rates
equally, in counts per 1,000 pairs. Keep counts of lines, pairs,
equal lengths, observed repeats and mutable pairs. No comparison
may hide a group or a cohort.

Use E1126's linear central 95% interval and median over all 39
cohorts. Flag under or over only if the observed value is outside
the interval and differs from the median by more than one per
1,000 pairs. For a model, report common raw underproduction only
if both readings flag UNDER, and report common raw overproduction
symmetrically. If raw and inventory underproduce in both readings
and the residual lies inside its interval and within one per 1,000
of its median in both, report inventory-linked underproduction.
If raw and residual underproduce in both and inventory is within
its interval and margin in both, report allocation-linked
underproduction. Other decompositions remain mixed. A cohort
interval is a finite diagnostic, not an equivalence or discovery
test. No historical inference or semantic evidence is established.

Exactly two E1165 frame passes and 780 E1126 generated checkpoint
passes per phase, pinned by the existing production output freeze.
These are new passes for this endpoint. Preserve the closed
original generation, parameters, audit and source roles. Literal
SHA history for the frames returned unknown within index coverage,
reconciled with E1165 and E1342–E1345. The checkpoint inventory is
bound to the sealed E1126 manifest and independently audited counts,
with no source or page retrieval. Local CPU, expected under one
minute per phase, cap 300 seconds and 32 MiB per phase. Save numeric
aggregates only, preserve partials and retire unused passes.
