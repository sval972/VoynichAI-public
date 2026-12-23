_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E743 — No nonidentity alphabet symmetry preserves this exact finite presentation

16 October2026. Exact result; P1 prediction fails. This is a model-symmetry
diagnostic, not a recovered key or proof that any short message has one reading.

## Plain-language explanation

**Question.** Could two letter assignments always look equally valid simply
because we can swap the letters throughout our entire vocabulary and rule set?

**Approach.** Count where each known unit occurs in the fixed word list and each
rule field. A swap preserving the whole system must preserve those counts. Test
all swaps still allowed by these necessary constraints, with exact checks.

**Finding.** All52 units have different profiles. Of these,51 occur somewhere in
the vocabulary or rules and one is unused. The only presentation-preserving map
is therefore identity. Our weak prediction that an active nontrivial swap would
exist is false.

**Significance and limits.** This eliminates one specific explanation of ambiguity
in this supplied model. It does not make an unknown short passage uniquely
readable, prove the model's whole output language has no other symmetries, or
assign sounds to Voynich. The source language, units, words and rules remain
experimental assumptions.

**Next step.** Investigate a separately qualified way to remove impossible letter
choices using complete relaxed word/rule paths. Keep all remaining alternatives
and do not retry the closed hidden-key case or increase its search cap.

## Formal object and exact result

The presentation has2257 unique exposed TRAIN word types,1468 compact joining
triples with multiplicities and52 literal units. Optional identity is treated
separately. Rule identifiers may be permuted; ordered fields and strings may not.
A unit bijection π qualifies only if π(W)=W and π(R)=R as a multiset.

Per-unit invariants count occurrences by word length/position and separately by
rule field, string length and position. Any qualifying π must send units to
identical profiles: applying π only permutes the collection's words/triples,
without changing those positional counts. All52 profiles are distinct, so every
unit is fixed. The active candidate bound is1; direct word/rule-multiset testing
confirms identity. Exact active and full presentation group orders are1. Every
unit orbit is a singleton. The one inactive unit contributes1!=1, not an
unobserved-letter recovery. No censor or checkpoint was reached; analysis took
about0.018seconds. The fixed caps were not changed.

If a nontrivial π had existed, replacing every word, rule and consumed/emitted
substring by its image would preserve nonoverlap, pending-prefix transitions and
terminal acceptance. A bijection between equal-multiplicity rule IDs would also
preserve labelled path counts. That gives a sufficient source of ambiguity under
this unweighted grammar. It is not a converse characterization of the accepted
language and does not include extra priors or anchors.

For example, a rule that never applies may break presentation symmetry while
leaving output-language symmetry intact. Also, the word set {a,ab,bb} has distinct
unit profiles, yet a two-occurrence anonymous repeated symbol can stand for aa
(two a words) or bb (one word). Trivial global presentation symmetry does not
certify finite-message key uniqueness. These are explanatory finite counterexamples,
not new Voynich predictions or successes on a cipher benchmark.

## Qualification and read-scope deviation

All15 fixtures pass, including independent full-permutation references, a cycle
whose equal profiles allow more permutations than actually preserve its words,
rule-field roles, multiplicities, inactive factorial/orbits, lazy factorial
enumeration, checkpoints and honest censors. The independent source audit scans
positions separately for each unit and verifies all profiles, exact singleton
classes, identity certificate, counts and orbits without producer helpers.

global words. That also decoded unused origin metadata and local type sets,
contrary to the protocol's literal minimal-read wording. The analyzer itself
received only alphabet, word types and rule triples. No origin/order/frequency
feature was used and no cipher/reference/provider-sequence file was opened.
This deviation is preserved explicitly, not retrospectively relabelled compliant.
The mathematical audit passes with that scope qualification. A saved minimal
presentation_input.json can support future work without reopening the container.

No protected corpus, native stream, new source, language score, fitting, GPU,
Azure, network or reset. Both storage guards are clean. This fixed presentation
study is closed; it neither rescues nor changes E735/E736.

[Protocol](../experiments/E743_GRAMMAR_RELABELING_PROTOCOL.md) ·
[Independent audit](../results/E743/v1/independent_audit.json) ·
Read-scope qualification.
