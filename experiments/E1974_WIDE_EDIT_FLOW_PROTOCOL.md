_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1974 - Reversible one-edit flow without the former cap

## Question

E1972 excludes a fixed-marginal pair family with equal matched
edit flows capped at half the independent nonrepeat mass. The
observed one-edit shortage exceeds the exact shortfall. That
failure might reflect the cap. Can any stationary reversible
one-edit kernel, at the same no-width-input probabilities,
match exact, substitution and insertion/deletion rates? Could
it be done by a constructive mixture of the two operation
types? This tests pair capacity rather than a fitted whole-page
production law.

## Two frozen input identities

Allow one producer and one auditor pass on each of two inputs.

- E008 strict typed TRAIN, `results/E008/v1/converted_loci.jsonl.gz`,
  SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
- E1972 curated aggregate, `results/E1972/producer.json.gz`,
  SHA256 `db83a6a53fe6daa055dcb858f67e58c214213303711e61ccc37e0653939c3c79`.

Both literal histories returned UNKNOWN_IN_INDEX_COVERAGE.
Manually reconcile E008, E1971 and E1972 scopes and output
hashes and E1775–77's differently conditioned rate tests.
Recompute only role probabilities, same-role independent
moments and graph capacities from TRAIN. Use the E1972 aggregate
for all-pair independent moments, measured rates and exact
frame and graph anchors. Both new phases independently match
the source identity, page and parity stock, vocabulary graph
counts and pair opportunities before assessing feasibility.
No supplemental pass on either input is part of verification.
historical data, images and external inputs stay out of scope.

## Fixed geometry and maximum flow

Use E1971 BOTH_LOCAL complete familiar probabilities, with
the target role and true other-fold familiar status supplied.
Keep all candidate widths and retain original literal pages,
opposite-parity donors and physical folds. True widths and
word identities do not enter individual word probabilities.
For a pair of targets in distinct lines of the same held parity,
allow coupling only when their original roles agree. Its two
marginals are then the same vector p. A reversible coupled law
has support on equal words and the one-edit neighbor graph.
Different roles and all uncoupled pairs retain independent
probabilities.

In a graph make a left and right copy of every nonisolated word.
Give each source and sink arc the floor of 10⁸ times p(w).
Give both directions of every allowed word edge a middle arc
with capacity twice 10⁸. Integer max flow gives feasible
off-diagonal mass with unused p assigned to the diagonal.
Symmetrize its two-coordinate distribution. Because capacities
were rounded downward, this preserves the original p exactly.
The same cut evaluated at exact p is an upper bound on the
unrounded maximum. Any valid stationary pair relation yields
a feasible transportation flow in this construction. Use separate
substitution and indel graphs and their union. Check flow
conservation and the cut identity independently, and retain
exact outward bounds to 10⁻¹² in the moment ledger.

## Rate regions

One nonnegative activation gamma up to 1 replaces the original
same-role pair law by some reversible graph law. Allow arbitrary
chosen graph law in each role cell. For a witness take the
equal-group average of actual rates. Let N be the same-role
opportunity rate, B total independent moments and b the
same-role portion. At substitution and indel flow rates x,y,
the three expected rates are

- `B_exact + gamma (N - b_exact) - x - y`.
- `B_sub - gamma b_sub + x`.
- `B_indel - gamma b_indel + y`.

The outer region requires nonnegative x and y, each under its
gamma-scaled upper capacity, and their sum under the union upper
capacity. It covers every eligible graph law. The inner region
uses the lower pure-flow witnesses and imposes the simplex
inequality x divided by the sub lower capacity plus y divided
by the indel lower capacity at most gamma. This suffices by
mixing the two certified pure laws and exact diagonal mass in
each cell. Impose ±1 per thousand on exact and the two one-edit
rates. Use outward uncertainty for exclusions and inward for
constructive witnesses. Both regions are rational polytopes.
Solve by exact elimination. Audit all projection endpoints by
enumerating feasible exact three-dimensional vertices.

Require 200 same-role opportunities with both pure lower
flows available across at least 25 physical
groups per witness. Report each witness's interval for gamma,
and their intersection with separate flow magnitudes in the two
witnesses. Check all one-group deletions with equal reweighting.
EXCLUDED means the outward interval is empty. CONSTRUCTIBLE
means the inward interval is nonempty. Otherwise report OPEN.
Stop with UNASSESSABLE on inadequate support. Joint feasible
pair rates need not arise together on a whole page.

## Qualification and resources

Compare sparse integer flows against the existing dense exact
reference on invented networks, check larger shape cost and
the exact witness and exclusion paths. An early invented run
qualifies the strengthened independent vertex assessment.
Native phases each have a 1,800-second cap, 512 MiB peak,
4 MiB canonical result and 1 MiB progress, with group checkpoints.
Preserve original starts and failed partials, retire unused
passes on failure, and do not retry or backfill.
