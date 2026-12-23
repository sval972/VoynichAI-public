# E2015 — Fixed-capacity whole-word wrapping on recorded runs

## Frozen inputs

One producer and one auditor pass on each exact eligible TRAIN
input from E1930. The strict E008 derived archive has SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The E1108 ZL and IT EVA link ledgers respectively have SHA256
3af43aa9af5f12f5ca2611231292930cd92af6f89715e604277bf11d8dcaca30
and 5029b62c5fefc9bbe003c1f3f3be78e14fd224b632c1d5e48d3c5ae7f1bc582f.
All three literal history queries are UNKNOWN_IN_INDEX_COVERAGE.
Use the authored E008/E1108/E1930 rosters and preserve prior exposures,
separate witnesses, strict punctuation/uncertainty handling and exact
closed scopes. E1146 and E1170 remain closed. No images, additional
derived body, old result container, grammar, protected, raw or outside
source. No output contains original word strings or ordered unit strings.

Use every accepted E1108 conservative link, expected 226 ZL and
1,213 IT in 35 and 43 physical groups. Chain links into maximal
connected directed runs, each with at least two lines. Do not bridge
any gap, paragraph barrier, ineligible record, page, witness or group.
Rebuild each chain independently from forward links and sorted ordinal
adjacency. Each observed line must fit, including the final member.
The last member's successor is never required and its potential
overflow is unscored. Keep the original first word of each successor.
The ordering and word cuts are supplied. They do not certify ink
geometry or historical writing order.

## Width premise and decision

Within one run let A_j be counts across completed line j, including
one gap for every neighboring pair of its words. B_i is the predecessor
line A_i plus one gap and the actual successor's first word. Evaluate
these separately for typed EVA codepoints and archived canonical unit
codes, using the same chain and words. Permit each chain and each
representation arbitrary nonnegative widths w for all symbols and
the gap. The fitted capacity C stays fixed across that chain. Solve
for a strictly positive common overflow margin t, subject to

- A_j times w at most C for every line.
- B_i times w at least C+t for every accepted transition.
- C and t nonnegative, and sum of w at most one.

If any positive margin exists, rescaling and arbitrarily small
perturbations allow positive symbol widths. The gap may be zero.
If no positive margin exists even on the relaxed nonnegative widths,
this additive fixed-capacity whole-word wrapping law cannot produce
all cuts of the run. Equality at capacity belongs on the fit side.
With a separate capacity for every line and positive widths, each
individual overflow can always be satisfied. Independently planned
cuts need no simultaneous fit/overflow inequalities. The experiment
falsifies a necessary condition for the fixed model. It cannot identify
which alternative actually occurred.

Check the exact group coverage first using the complete registered
rosters before sign interpretation. Require 100 links across 25
groups per witness. The primary binary event is infeasibility in
both typed representations on the same chain. Average equally
across chains within groups, then give groups equal weight.
Apply the existing 2,000-resample interval and all group deletions
with seeds 2015000 and 2015100, and a practical recurring prevalence
margin of .05. Require the point and all deletions above .05 and
the lower interval endpoint above zero for recurrent incompatibility.
Both passing gives BOTH_RECURRENT, one passing gives a named
witness-level result, zero joint contradictions gives ZERO_JOINT_IN_SCOPE,
otherwise OPEN. Insufficient coverage yields UNASSESSABLE. Even rare
infeasible runs are exact counterexamples to the universal premise.
Report per-representation counts, joint feasible chains and the
uniform unit-width/zero-gap case descriptively. For causal inference,
keep the supplied geometry, potential transcription errors, variable
glyph widths, shapes and physical margins in view. Repeated TRAIN
measurements do not count as independent confirmation or translation.

## Exact implementation and qualification

Use integer geometry and rational arithmetic. The producer maximizes
t in the inequalities above. The auditor solves the alternative
certificate problem with separate convex combinations of overflow
and fit rows. If the overflow combination is componentwise at or
below the fit combination, no nonnegative width can satisfy all
strict overflows. A positive certificate mass gives this impossibility
proof. The dual optimum at zero gives feasible rational widths with
a strict margin. Both phases share the same small exact dictionary
pivot routine. Independently validate all saved feasible or infeasible
certificates by direct exact substitution. Separate files retain each
phase's certificates, with geometry in the identical analysis output
and no recorded word strings.

Invented controls include tight equality, fit alone, wrap generated
from a fixed count limit, a reweightable case missed by uniform widths,
a negative certificate requiring multiple rows, variable known
widths and an exhaustive finite optimization check of exact pivoting.
Verify full-size ingestion, group thresholds, two-phase proof checks,
closure and exact equality of the analytic outputs. Use CPU only.
Per phase cap 600 seconds, 512 MiB, 4 MiB decoded result and 4 MiB
proof file, 1 MiB flushed progress. Iteration guard per finite
system and time/memory checkpoint per group. Preserve original
failures and partial proofs. No retry after native activation.
Verify new outputs and receipts only.
