# Unregistered option: length-profile conflict learning

Design note only. Do not execute or assume it is justified before E644's blind
versus oracle-length calibration is independently audited. Existing string
backend E583/E585 already failed to recover positive examples under its limits;
do not present another unqualified string solver as a new solution.

If supplied lengths substantially improve known-key recovery, a possible next
question is whether exact finite refutations can exclude many length profiles
at once. This would preserve the original one/two-atom parent, dictionaries,
source alphabets and observation groups. It would not infer a physical glyph
alphabet or any word meaning.

For a complete profile theta, exact-length support is the subset of complete
unbound support rows whose bound unit codes have theta's lengths. A negative
DAG checks all those rows. To generalize it to a partial length cube L, inspect
each node's chosen ORIGINAL unbound factor. A row is harmless if it conflicts
with the node key. Otherwise it must either have a matching child proof or
contradict an assumed length in L. For each omitted, key-compatible row, collect
the units on which its code length differs from theta. These are obligations:
L must hit every such set. A greedy hitting set followed by redundant-assumption
deletion may find a smaller sufficient cube; do not call it minimum-cardinality.

An independent verifier must walk the original factors, validate every excluded
row and exact child-key union, and prove the root under ONLY L. Full-profile
filtered row indices must be remapped by literal binding identity to original
indices. All assumptions must be typed unit-length pairs, consistent with theta.
Digest/source bindings and unused full alphabet capacity remain explicit.
Proof graph node assignments are branch conditions, not hidden fixed lengths.

Length-specific capacity contradictions have separate certificates: more than
A units forced unary, or more than A² units forced double. A+1/A²+1 matching
assumptions suffice; original common-domain failure can have an empty cube.
Never confuse these with a language rejection or a failure of an untested
dictionary/encoder family.

Qualification would need exhaustive small full keys for every accepted cube,
checking that no satisfying parent key agrees with its assumptions; malicious
omitted rows/assumptions/index remapping tests; planted larger controls; and
proof/counter/resource censors. A trace derivative of E643 must first preserve
all existing profile answers. No native use before known-positive recovery.

Only then consider a length-only Boolean scheduler: propose a profile, solve
its exact word equations, accept a literal positive or add the negation of a
VERIFIED cube. UNKNOWN profiles may be scheduled around temporarily, but cannot
become permanent logical exclusions. Exhausting a scheduler that temporarily
skipped unknowns proves nothing about the parent. Keep proven clauses separate
from resource backlog. Do not enumerate2^Mnative profiles without a bounded,
registered, calibrated plan.

This is an elementary constraint-learning design, with novelty/prior art
unassessed. Its usefulness depends on whether cores are smaller than full
profiles and whether known controls recover without privileged teacher lengths.
E644 can instead show that another bottleneck dominates, in which case revise
or retire this option. External physical/semantic evidence remains a separate
requirement for actual decipherment.
