# E1464 — Do endings reuse or avoid earlier signs?

Cycle 78 block 4. E1463's fitted single-position cues did
not distinguish the observed ending assignments. A fixed
sign-reuse mechanism favors the assignment with more signs
shared by prefixes and endings, while dissimilation favors
less overlap. A strictly local law gives equal assignment
odds. E1175 measured immediate repetition of multi-sign
blocks. This test ignores the order of remote shared signs
and controls the immediate joining context exactly.

Use each phase's exact sealed E1463 TRAIN result. Keep all
fixed pairs, even if the original single-position cues tied.
Reconcile identities, matched length, roles, joining context,
original pair support and unmatched counts. Never re-pair.
For a prefix x and ending s, drop x's final two signs, then
count the multiset overlap with s. Repeated signs contribute
at most their smaller count in the two strings. Let A be the
sum of the two observed overlaps and B the sum after swapping
endings. A variable pair has A != B. Require 40 such pairs
in at least 12 physical groups per witness. Retain all ties,
but use the variable subset for the primary contrasts.

LOCAL gives both assignments equal weight. REUSE assigns
weights 2^A, 2^B. AVOID assigns 2^(-A), 2^(-B). Normalize over
the two assignments. The score differences are bits per
variable pair, equal group weight, 2,000 paired group draws
with seeds 1464000/1464001 and the established near-zero rule.
Also report observed excess overlap (A-B)/2 over equal odds
on the same denominator and resamples. REUSE_ADVANTAGE or
AVOID_ADVANTAGE requires both superiority contrasts >.01
with positive lower endpoints in both witnesses and overlap
in the corresponding direction by >.05 with its range
excluding zero in each. If only the overlap direction meets
this criterion, report DIRECTION_ONLY. Otherwise UNRESOLVED.
Report both signs and all contrasts. No fitted strength,
subgroup rescue or assumption that the cut is morphological.

Two exact derived numeric TRAIN passes. No frames, original
inputs, images, external, protected or nested runner access.
Audit multiset counts with explicit sign matching and exact
rational weights, and use alternate group bootstrap. Owned
fixtures check duplicates, overlap ties, exclusion of the
local context, complementarity and the output envelope.
90 seconds and 4 MiB per phase. Preserve failures and retire
unused passes.
