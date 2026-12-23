# E727 — Exact finite lexical junction relation qualification

16 October 2026. Register AFTER LR102 source review and BEFORE implementation,
qualification outcomes or any new natural-language experiment. New mechanism
control, not a rescue of closed E724–726 masks/forecasts.

Implement the finite, one-step, parallel-disjoint analysis definition of
LR102 PDF pp34–35. Explicit finite integer-unit alphabet, nonempty finite
lexicon, labelled finite rules `[x]u|v -> w`, terminal rules, and an explicit
empty optional identity rule. Lexical word j must equal incoming_v + s + x + u;
output is s+x+w, with incoming_v empty initially and outgoing_v empty finally.
Nonterminal nonoptional rules require nonempty u,v,w; final u nonempty and v
empty, w may be empty. No cascade/transitive replacement, phoneme conversion,
inferred dictionary, learned probabilities, unknown key, or language claim.

Require weak non-overlap before inverse compilation, using the exact p35
context-overlap predicate. Reject the p37 counterexample (abstract integer
renaming), empty lexical words, nonterminal cancellation and malformed rules.
The semantic decomposition itself must never double-consume context.

Forward: all rule choices for a supplied finite lexical-word sequence.
Inverse: exact reachable state graph (surface position, incoming prefix),
count ALL labelled analyses with arbitrary-size integers, enumerate only a
declared bounded witness list. Internal zero-output edges are allowed only
for optional rules that consume a complete incoming prefix; they move from
nonempty to empty incoming state and cannot cycle. Assert this rank property.
Count derivations, not distinct translations; distinct rule IDs remain distinct.

Resource policy: max10000states, max100000edges, 600s/64MiB per qualification
phase; explicit censored status/count=null on graph resource failure. Witness
cap16 normal, also0/1/3 fixture cases; witness truncation must not invalidate
an exact total. Unknown alphabet units or duplicate IDs/words reject. No
acceptance of empty word sequences. Defaults may not be silently raised.

Fixed fixture families: identity with competing word lengths; junction fusion;
prefix consumption followed by empty identity emission; retained left context;
terminal deletion; multiple replacements for the same input pattern; exact
source context-overlap rejection; empty lexicon and malformed/cancelling rules;
no solution; graph caps; witness caps; large ambiguous identity system.

Exhaustive qualification grid: these SIX binary-unit systems, all31 surface
strings of lengths0..4, no source-derived token corpus:
1. L={0,00,1}, optional only.
2. L={0,00,1}, plus 0|0 -> 1.
3. L={0,1,01}, plus 0|1 -> 0.
4. L={01,10}, plus [0]1|1 -> 0.
5. L={0,1}, plus terminal 0|# -> empty.
6. L={0,1}, plus 0|1 -> 0 and 0|1 -> 1.
Compare every count and bounded witness to an independently coded literal
prefix-pruned enumeration, with exhaustive word bound 2*surface_length+2.
Justify that bound from strict positive nonoptional emissions and at most
one internal empty transition between positive transitions. Producer uses
graph dynamic programming; verifier may not import its relation helper.

Additional fixed ambiguity control: optional-only L={0,00}, surface100zeros;
exact count equals the independently computed composition/Fibonacci recurrence,
retain only3witnesses. This tests honest uncertainty, not unknown-language
reading. Source counterexample L={bd,ia}, rules [b]d|#->e and a|b->c must be
rejected at compilation; the naive purported surface ice is NOT evidence of
a sound analysis. Literal letters are abstract names, not Sanskrit units.

Predictions P1 all correctness/rejection fixtures pass; P2 all186 small-grid
counts agree with independent enumeration, including every admitted witness;
P3 large count remains exact while witness list is explicitly truncated;
P4 graph cap exhaustion reports CENSORED, never no-solution/unique. A failure
requires preserved diagnostics/additive repair and does not change the grid.

Freeze code before qualification; freeze outputs before independent audit.
Run CPU under storage guard. No GET/source/image/native/protected text,
dictionary lookup, GPU, Azure, package install, reset, contact or publication.
Expected local runtime under2minutes and storage below64MiB. Preserve all
negative results; report includes non-expert section. Close scope after grid.
