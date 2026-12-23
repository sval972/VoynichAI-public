_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1691 — Are length-changing variants better explained by stretching i/e runs?

## Bounded decision

1. Select a proper length-changing donor contrast. E1690 compares
   substitutions and still misses adjacent relatives in IT. E1621
   and E1637 constrain literal i/e duration. E1159's full mixed-edit
   model missed its criterion and did not isolate duration. E1456
   supplies the extra sign and studies its site. E1457 supplies line
   inventory and leaves incidence of ordered length variants open.
   Here two complete conditional word laws predict the actual
   spelling and generate relatives at the same coverage and donor
   budget. Stretch predicts repeated i/e, while general insertion
   and deletion can also predict other novel variants.
2. Park further tuning of same-length sign-affinity weights.
3. Park new physical/source or protected access at current scope.

## Fixed input and shared information

Use pinned E008 derived TRAIN once per phase. SHA history UNKNOWN,
reconciled with E008, E1588, E1620, E1670/72 and E1683/88/90.
Reproduce 3,047/7,704 admitted and 816/1,850 original off-fold
unfamiliar words. Omit actual first words. Use literal role,
layout, length, exact endpoints, original offset and retained
slot. Keep the two witnesses separate. No prior result payload,

Reuse the E1688 SHARED binary gate and base spelling law within
both membership branches. At each slot all models forecast its
full word, with membership latent. A cross-length donor is any
earlier admitted word on the same page with the same endpoints
and length exactly one shorter or longer. No supplied later word.
NO_EDIT uses the shared baseline. The two edit laws use the same
cross-length donor count n and an edit attempt with probability
n/(7+n), inside the unfamiliar branch. Choose an occurrence
uniformly. If its edit law has no legal novel output, fall back to
the shared baseline without resampling a donor.

GENERAL chooses a uniform interior insertion site and sign for a
shorter donor, or a uniform interior deletion site for a longer
donor. STRETCH uses only sites where insertion duplicates a
neighboring literal i or e, or deletion shortens a run of i or e.
In either law restrict to outputs absent from the off-fold stock
and choose uniformly over remaining actions, retaining multiplicity
when different sites yield one spelling. Other word probabilities
remain positive through the baseline. This comparison addresses
typed changes, with no inference of a physical pen stroke.

## Frozen decisions

Require 50 strict-novel words in 12 groups, 30 reachable by GENERAL
in 10 groups and 15 reachable by STRETCH in eight groups, each
view. Strict novel excludes both off-fold stock and earlier
same-shape spellings. No probability fit if support fails. Primary
STRETCH or GENERAL must beat both rivals by >.02 bits per strict
novel word with positive lower endpoints in both views. Report
complete all-word scores separately. Use 2,000 paired group draws
at 1691000 plus twice view index plus cohort index.

Generate 49 cohorts per law/view with common membership seed
1691100 + 10000*view index + replicate and spelling seed
1691200 + 10000*view index + 100*law index + replicate. Verify
identical membership choices across laws with their own spelling
histories. Use E1672's joint panel and the fixed adjacent
same-endpoint/different-length opportunities. On those pairs also
compare any interior length edit and the literal stretch subset.
Require 100 such opportunities across 12 groups in each view for
joint assessment. Preserve envelopes and five-per-1,000 margins.

Qualify both directions and repeated-site multiplicity, exact
known-stock subtraction, observed target reachability, matched
binary streams, native layout loader and full-size owned audit.
Novel rejection has a 65,536-attempt safety stop. Expected under
two minutes per phase, hard 180 s, 512 MiB, 16 MiB final and 4 MiB
progress. No native retry or scope expansion. Preserve failures
and retire unused passes. No history, language or meaning claim.
