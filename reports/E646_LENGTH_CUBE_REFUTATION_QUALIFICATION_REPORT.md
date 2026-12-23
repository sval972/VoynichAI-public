# E646: verified length exclusions qualify on artificial cases

## Plain-language explanation

**Question.** When a proposed combination of letter lengths fails, can we safely
rule out a whole set of similar combinations, rather than checking each one?

**Approach.** Record why a combination fails. Find a sufficient subset of its
length assumptions, then have a separate checker examine every original candidate
mapping using only that subset. Exhaustively compare with every possible key in
small examples, plus larger constructed examples and tampered-proof tests.

**Findings.** All 71,568 answers and original search counters match the established
method: 58,549 possible, 13,019 impossible. Every impossible case yields a verified
exclusion. In 3,963 cases fewer assumptions suffice; 1,049 require no length
assumptions because the underlying artificial model itself is impossible. No
accepted exclusion removes a fitting full key. All 45 correctness fixtures pass.

**Limitations.** These are artificial cases, mostly tiny, not a demonstration
that we can infer Voynich's lengths or meaning. Many exclusions still need all
three assumptions in the small examples. We find a sufficient subset, not a
provably smallest one. Practical speedup on larger unknown-length problems
remains untested. Empty exclusions concern these exact artificial models only.

**Next step.** Qualify a length-only proposal mechanism, keeping proof-backed
exclusions separate from temporarily skipped unfinished searches. Then test
blind recovery on the known multi-expansion controls before any native use.

## Exact predicate and independent checks

The E643 wrapper is copied immutably with only its generic engine import changed
to E640's traced engine; the exact derivation receipt and original remain. All
original answers, positive witnesses, negative labels and node/state counts
agree under the same bounds; trace fields and timing are additional.

For small models, all eight frozen profile tables are united. The independent
audit checks each original factor's semantics against literal raw equations on
all 1,499,520 model/full-key comparisons. Scale factors are compiled by the
qualified unbound compiler. Every used original factor compilation is complete.
The checker imports no producer, compiler or decision engine.

A generalized proof uses the first matching ORIGINAL row indices, not merely
the filtered rows of its starting profile. Every compatible original row must
have an exact-assignment child proof or disagree with an explicit length
assumption. The verifier checks all nodes, exact child unions, exhaustive row
coverage, postorder, digest, capacity and empty-key root. The induction applies
under only those assumptions. Greedy hitting-set selection and redundant deletion
do not establish global minimality or algorithmic novelty.

Cube sizes among 13,019 accepted negatives: zero 1,049; one 1,122; two 1,792;
three 9,056. These counts mix profile-capacity and graph cases and repeat related
models/profiles; they are not independent research observations or speed estimates.
All possible unrestricted small-parent keys are checked against each accepted
cube; 856,675 comparisons have no overlap.
The verifier checks 7,588 graph nodes in the bulk audit.
Larger known-positive teachers remain possible; contradictory single-word scale
cases have independent literal negative truth. UNKNOWN never supplies a cube.

Producer body31.79seconds; audit32.66seconds, descriptive only. Both guards
terminate cleanly, no physical storage events. The initial developmental deep
fixture used shared atoms and hit an ownership contradiction too early; its
failed depth assertion is preserved. Distinct owned atoms then exercise a deep
odd-cycle refutation. This correction precedes bulk freeze; no engine change.

No native/real-control search, protected/source/image exposure, source changes,
GPU/Azure, publication/contact, reset, language selection or decipherment.

[Protocol](../experiments/E646_LENGTH_CUBE_REFUTATION_QUALIFICATION_PROTOCOL.md),
audit,
derivation.
