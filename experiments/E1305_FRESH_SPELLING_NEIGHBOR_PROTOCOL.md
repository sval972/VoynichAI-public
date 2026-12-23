# E1305 — Do earlier neighbors predict a fresh spelling?

4 November 2026. Cycle 46 block 5 decision and prospective protocol.

Select a test without a supplied donor or edit distance.
E1304 finds no clear preference between generic and donor-linked
neighbors within a two-change shell. E1299 tests an occurrence-
weighted variant law that includes exact repeats. E1282 tests
weighting for exact within-line reuse. Here a local vocabulary
can predict which previously unattested spellings are near its
types. A frequency-sensitive mechanism further predicts that
repeated neighbors improve the distribution inside that set.
Preserve prior closures. Park further two-change comparisons.

Use exact E1165 EVA derived TRAIN frames and corresponding
E1190, E1193 and E1198 archives. Four frame and twelve archive
passes. Verify E1290 support, identities and event hashes and
E1291's exact-match count. Reconcile bounded history through
E1182, E1290, E1291 and E1304. No raw, protected, external,
image input or new fit.

Use each E1290 target whose spelling is absent from its exact
older-page pool. Keep the same length and preceding glyph.
Let A be the pool's set of spellings, and N the spellings
outside A that differ from at least one pool type by one glyph.
BASE is the frozen stopped spelling law conditional on length
and exclusion of A. SUPPORT doubles weights in N and normalizes.
COUNT keeps exactly SUPPORT's total probability on N and its
outside distribution. Inside N, COUNT multiplies weights by
1+h, where h is the fraction of all pool occurrences that
differ by one glyph, and renormalizes within N. Both use the
same total preference for N. If N is empty both equal BASE.

Require 100 fresh targets in 15 groups, 30 observed neighbor
and 30 observed nonneighbor targets in eight groups per category,
and 60 targets with unequal within-N frequency weights in ten
groups, per view. Cap four million distinct candidate evaluations
and 25 million factors per view. Otherwise retain support
without scoring. Compare equal-group bits per target with
2,000 paired group draws, seeds 1305000/1305001. A law wins
if it beats both rivals by .01 bits with positive lower bounds
in both. Otherwise UNRESOLVED. Report the pooled results and
the observed and expected neighbor counts.

Enumerate the exact union with producer occurrence counts
and auditor wildcard signatures. Verify all normalized laws,
equal allocated mass, exact-type exclusion and deterministic
cases on owned data. Expected under two minutes per pass,
caps 300 seconds and 32 MiB. Preserve partials and retire
unused passes. This compares spellings given fresh status
relative to the donor pool. It does not predict fresh status
or supply meanings.
