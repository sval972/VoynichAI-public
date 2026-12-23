_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E746 — Boolean constraints for a common key and a valid text path

16 October 2026. Source-free qualification complete; P0/P1/P2 PASS.
No natural passage, native transcription or manuscript image was used.

## Plain-language explanation

**Question.** Can we express all the requirements for a decoding key together,
instead of storing thousands of separate guesses about partial keys?

**Approach.** We turned each requirement into true-or-false statements: every
symbol represents exactly one letter; different symbols represent different
letters; and at least one full sequence of allowed words and rules must spell
the text under that same key. We tested this on nine tiny artificial systems
whose complete answers can also be found by trying every possible key directly.

**Finding.** The Boolean method returned exactly the same 12 valid keys as the
independent exhaustive calculation across all nine systems. It also correctly
rejected an example where the parts look locally compatible but cannot all use
one key. An independent checker verified the successful answers and every step
in the small proofs that other answers do not exist.

**Significance and limits.** This gives us a checked representation of global
consistency. It does not yet give us a fast solver for a real passage, establish
a Voynich language, or read any manuscript word. The current reference solver
is intentionally small. The earlier searches remain failed within their limits.

**Next step.** Determine whether a maintained solver has a compatible, pinnable
local package. Qualify that backend separately on these exact cases before any
new natural-language control. Any future candidate must have a separately
checked full key and word/rule path. A solver's bare “no solution” message is
insufficient for a scientific impossibility claim.

## Representation and finite equivalence argument

For visible label c and plaintext unit u, X(c,u) is true if that assignment is
used. Each label has exactly one value; each unit belongs to at most one label.
N(i) marks an active grammar node and E(i,j) an active outgoing labelled edge.
The root is active. An active node requires at least one outgoing edge. Each
active edge implies its source, its nonterminal child and all its literal key
assignments. A complete graph with no viable root creates an empty clause.

The encoder rejects incomplete graphs and non-increasing edges. Rank is
(output position, empty-prefix indicator); this permits the qualified
zero-emission identity step that clears a nonempty pending prefix.

**Path/key implies model.** Set the true key variables, the nodes and edges on
one successful path to true and all other path variables false. The exactly-one,
injectivity, continuation and assignment clauses all hold.

**Model implies path/key.** The key clauses give one injective visible map.
Starting at the active root, the continuation clause supplies an active edge.
Its literal assignments agree with that same map, and its child is active unless
terminal. Strictly increasing rank in a finite graph prevents a cycle or an
infinite walk; continuation prevents a dead end. Therefore a successful terminal
path exists under the common map.

At most one outgoing edge is deliberately not required. Several compatible
paths may be active. This is an existence encoding, not a path-count encoding.
Distinct-key enumeration blocks the complete visible map after each answer;
only a checked final UNSAT proof establishes enumeration completeness.

## Fixed tests and results

The [preregistered protocol](../experiments/E746_BOOLEAN_PATH_KEY_QUALIFICATION_PROTOCOL.md)
used unchanged E744 cases A–I, alphabets at most three units and targets at most
four. Each graph is the first complete relaxation graph with uniform initial
domains. No case substitution, natural control, alternative solver or parameter
search occurred. Sixteen scientific fixtures covered rank, cardinality, invalid
models, parallel analyses, blocking and honest decision/time censors.

| Case | Variables | Clauses | Exact distinct visible keys |
|---|---:|---:|---:|
| A | 10 | 19 | 2 |
| B | 8 | 14 | 2 |
| C | 8 | 14 | 2 |
| D | 9 | 15 | 3 |
| E | 11 | 22 | 3 |
| F | 3 | 5 | 0 |
| G | 6 | 12 | 0 |
| H | 10 | 19 | 0 |
| I | 17 | 45 | 0 |

Across nine cases: 82 variables, 165 base clauses, 35 full injective assignments,
12 valid keys. Multiple derivations of a key did not increase its key count.
Case I has a viable local graph and the old nonempty relaxation fixed point,
but its common-key formula is UNSAT. Its result illustrates the stronger global
consistency requirement; it says nothing about a real language or manuscript.

The deterministic reference DPLL solver uses the first available unit clause,
then the first literal of the shortest unresolved clause, positive branch first.
No corpus score, language prior or candidate ranking is used. Fixed limits are
10,000 decisions and 30 s per call, at most 100 keys per case. All main calls
completed; the two intentional censors retained no false impossibility claim.

## Independent verification and preservation

The auditor imports no producer compiler, encoder, pruner or solver helper. It
reconstructs the literal finite rules, complete local graph, Boolean variable
ledger and clause multiset. It independently enumerates all word/rule products
for all 35 full maps and constructs a satisfying model from every one of the
12 valid reference paths, checking the converse direction constructively.

It checked **58 solver answers, 77 proof-tree nodes, 430 unit inferences and
15 decision nodes**, including every conflict clause, both branches of each
UNSAT decision, all SAT models, all full-map queries, blocking clauses and final
enumeration proofs. These are small, fully checked proofs, not trust in a solver
status string. The two intentional decision/time censors were separately checked.

The work ran locally in seconds, with no new dependency, download, GPU, Azure,
reset, native text or protected evaluation. Existing solvers and all earlier
failures/results remain unchanged. Source-free scope is closed.

[Results](../results/E746/v1/summary.json) ·
[Independent audit](../results/E746/v1/independent_audit.json)
