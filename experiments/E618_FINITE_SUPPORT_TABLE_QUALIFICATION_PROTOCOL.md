# E618: exact shared-key finite support-table solver qualification

Prospective source-free qualification before any native table solve. The input
is a mandatory injective partial key and a list of OR factors, each a list of
literal injective partial-binding rows. A complete key must extend the base and
at least one row of every factor. Empty factor is false; empty row is true.
Original unrestricted code capacity, not observed row-value count, determines
unused-unit completions. No dictionary, word meaning, global UD or language score.

New engine indexes rows with bit masks for unit-value and codeword ownership
conflicts. DFS chooses an unresolved factor with fewest compatible rows and
memoizes literal partial assignments. Exact duplicate rows may share computation,
retaining a supporting original input-row index. Every chosen row must share
one injective key. A positive saves a projected literal key, original P(D-s,M-s)
completion count and one original supporting row per factor. Exhaustion alone
permits negative; node/state/time censors remain UNKNOWN. Scope: <=64 units,
<=4096 scalar atoms, L1..8, D<=2^31, <=128 factors, <=100,000 rows/factor,
<=1,000,000 total rows. Compile/indexing time included in the budget.

Fourteen fixtures. Exhaustive two-unit/length-one families: seven possible
partial rows over atoms a/b, all128 row subsets as factors, all8,256 unordered
factor pairs, each under all7 possible base partial keys =57,792 questions.
Independent oracle checks both full keys, witnesses and completion cylinders.
Add10,000 seed618 three-unit/length-two cases with0..5 factors of0..8 arbitrary
valid partial rows and random base; oracle enumerates all120 full keys.
Add1,000 original59/242-atom,37-unit planted-positive cases with<=8 active units
and1,000 explicit contradictory-factor variants. Preserve full original capacities;
known planted/contradiction evidence is AUDIT_ONLY, not producer input.
Total69,792 questions; all expected to complete and agree.

Producer caps:100,000 nodes/states,1 second/question,600 seconds phase; audit600
seconds,256 MB artifacts. Deterministic source-free inputs frozen first, output
batches of1,000, stop marker cache/E618_STOP_AFTER_CURRENT_QUESTION. Independent
auditor imports neither engine nor producer, checks full-key sets and every
positive completion cylinder / original-row support. Large positive controls
have separately verified complete-key extensions; large negatives have literal
incompatible mandatory factors. No new native text/images/protected partitions.
Native E617 table application requires a later separate registration.

Plain-language report, negative results/censors, source hashes and local commit
required. No assertion of formal verification, novelty or decipherment.
