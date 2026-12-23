_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1447 — Does terminal y placement depend on the next q at fixed preceding spelling?

Cycle 75 block 3. E1109 held the following word's exact
remainder fixed when testing q placement. E1114's two-sided
test lacked support and remains closed. E1378 tested the two
edges of the same word, and E037 tested terminal r/m and line
position. This test changes which spelling is controlled and
which sign is reassigned. A composition-only law predicts
exchangeable terminal y within the preceding-base strata.
A boundary-sensitive law predicts y is more frequent before q
even with that base composition fixed.

Use each exact E1165 TRAIN frame separately. For every
ordinary within-line junction, take the preceding word and
remove one terminal literal y if present. Keep nonempty
remainders, record empty remainders as exclusions, and fix
the following word's initial q status. Strata are exact
preceding remainder, folio side and the following word role
(second, last, interior, second priority). Reassign y only
within each stratum while preserving its count. No q flag
changes under this operation, since each reassigned word
retains a nonempty remainder. The following word's exact
spelling is not a conditioning variable.

Compare uniform placement to an explicit law weighting
each assignment by two per y-before-q event. With N slots,
Q following q flags, K y endings and A observed joint
events, the uniform exact mass at a is
C(Q,a)C(N−Q,K−a)/C(N,K). The tilted law multiplies by
2^a and renormalizes within each stratum. Combine independent
reference strata exactly, using the preserved E1109
calculation and an independent rational recurrence. Report
exact likelihood ratio, observed/expected/excess, reference
tails, group support and group concentrations. Deterministic
strata remain in the total but cannot change the excess.

As in E1109, require >=50 occurrences in variable strata,
A variable stratum allows more than one joint count.
Otherwise UNASSESSABLE_SUPPORT, with no likelihood or tail
in either witness. NEIGHBOR_SUPPORTED requires the fixed
tilted law to beat uniform and the upper exact reference
tail to pass .05 after Holm adjustment across the two
witnesses. If both likelihood ratios are <=1 label
FIXED_OR2_UNSUPPORTED; otherwise INCONCLUSIVE. These exact
reference probabilities do not calibrate adaptive discovery
or make the witnesses independent. A gain would constrain a
preceding-composition-only account but cannot identify the
direction of historical choices, linguistic structure or
the meaning of either sign.

Four exact derived E1165 TRAIN passes, E1404/E1446 and
E1109/E1114 exposures and closures retained. Retain each
junction identity, flags and checksum of its unaltered base,
not a new raw spelling ledger. Alternate slicing and exact
count recurrence, with owned fixtures for margins, ties,
normalization and first-sign preservation. No raw, image,
annotation, external or protected access or old verifier.
90 seconds and 4 MiB per archive. Preserve original failures
and retire unused passes.
