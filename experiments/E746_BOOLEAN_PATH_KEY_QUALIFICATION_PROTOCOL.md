# E746 — Source-free Boolean path/key equivalence qualification

16 October 2026. Register before implementation and outcomes. New global
constraint representation, not a retry, traversal change or budget increase for
closed E735/E745 cases. Do not run any natural or native case in this scope.

Question: can a finite complete grammar-path graph and one injective visible
key be expressed as Boolean constraints with independently checked certificates?
For each visible label/unit create X(c,u); exactly one per label and at most one
label per unit. Create active-node N(i) and chosen-edge E(i,j) variables. Require
root active, active node implies at least one outgoing edge, chosen edge implies
its source and its nonterminal child active, and chosen edge implies all of its
literal label/unit assignments. Graph must be complete and strictly rank-acyclic.
No at-most-one outgoing condition is needed: a satisfying model gives a common
key and at least one terminal path. Multiple compatible paths are not key counts.
If no viable root, encode a contradiction. Nonempty local domains alone not SAT.

Prove both directions: an actual key/path extends to a satisfying model; every
satisfying model has a root-to-terminal path and one injective common key. The
claim applies to the finite supplied graph, not a historical language/cipher.

Use the unchanged nine E744 artificial cases A–I, alphabet <=3, target <=4.
Reference all 35 injective full maps and direct finite word/rule path products.
Build complete graphs with unchanged E744 qualified local relaxation. Freeze
encoder/solver/tests before output, then freeze output before independent audit.
Every key enumerated by SAT gets a blocking clause for its FULL visible map;
enumeration complete only when final CNF is proved UNSAT. Repeated paths must
not inflate distinct-key counts. Return SAT/UNSAT/CENSORED separately, exact count
null under censor. Retain full literal CNF, variable ledger, all models, extracted
edge paths, blocking clauses and recursive solver proof traces.

Implement a small source-free deterministic DPLL reference solver, no install:
first unit clause in original order, then first literal of shortest unresolved
clause; positive branch before negative; no learned language/model heuristic.
Max10k decisions/30s per call, <=100 accepted keys per case, <=256MiB results.
Expected seconds, local CPU only. No claim it scales to natural passages. A
different qualified solver would need separate registration before later use.

Scientific fixtures must cover cardinality/injection, empty/nonviable graph,
terminal and zero-emission rank, malformed/cyclic/incomplete graph rejection,
parallel analyses sharing a key, SAT and UNSAT proofs, honest decision/time
censor, false SAT-model rejection and key-blocking uniqueness. Include fixed I:
local nonempty FIXPOINT but no globally consistent key, no target substitution.

P0 all fixture/CNF/proof/independent checks pass; P1 SAT-enumerated keysets exactly
equal all finite direct references for nine cases; P2 I is globally UNSAT despite
nonempty relaxed fixed point. Independent auditor imports no encoder/solver/
pruner/compiler helpers: rebuild literal clauses, independently check all proof
unit steps/conflict clauses/decision branches and SAT models, reconstruct direct
path products and all key-blocking enumeration. No unverified UNSAT conclusion.

Resource/checkpoint: output after each artificial case, stop cleanly at case
boundary if allowance near human target. No natural/source acquisition, native
or held-out text, GPU/Azure/network/install/reset. Existing code/results unchanged.
Plain-language report with scope, limitations and next gate. Local commit.
