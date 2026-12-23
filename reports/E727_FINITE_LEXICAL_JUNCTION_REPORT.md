# E727 — Exact finite lexical junction control

16 October 2026. COMPLETE; fixed qualification grid CLOSED. No natural-language
or native experiment. P1–P4 pass within the preregistered scope.

## Plain-language explanation

**Question.** Can we correctly undo a known set of word-joining rules while
keeping every possible answer and detecting unsafe rules?

**Approach.** We built a small exact solver from the relation clarified in
LR102. It receives its alphabet, dictionary and joining rules explicitly.
We checked it against a separate program that lists all allowed possibilities
in small cases. The controls include a published example of an unsafe rule
interaction, a word that disappears at a boundary, and limits on computation.

**Findings.** All 32 correctness tests and all 186 small comparisons passed.
The solver correctly preserves ambiguous answers: a longer artificial example
has 573147844013817084101 valid analyses. It counts all of them exactly while
returning only three examples, clearly marked as an incomplete list. When
resources are deliberately too small, it reports an unfinished calculation.

**Why this matters.** A program must not confuse finding one possible reading
with proving that reading correct. We now have a checked component that can
retain the alternatives when word boundaries and joining changes interact.

**Limits.** This component was given the entire artificial system. It did not
discover a language, recover a cipher key, learn a Sanskrit dictionary or read
Voynich. Even perfect handling of a known rule system does not select its
correct interpretation from a large set of possible readings.

**Next step.** Determine whether a documented, reproducible natural-language
rule inventory can be acquired independently of our recent failed predictor.
Only then consider a frozen natural-language control; do not promote this
artificial qualification to evidence about Voynich.

## Method and source relationship

The implemented relation uses the lexical decomposition in Huet's author-hosted
paper pp34–35, with the strictness and weak non-overlap qualifications on
pp35–38. [Primary paper](https://gallium.inria.fr/~huet/PUBLIC/tagger.pdf).
LR102 preserves exact source bytes, edition uncertainty and read scope.
This is an independent implementation of the bounded relation definition,
not a reproduction of the author's compiled trie or full Sanskrit tagger.

Each supplied lexical word is partitioned into an incoming consumed prefix,
free middle, retained outgoing left context and consumed outgoing suffix.
Its emitted piece is the middle plus retained context plus replacement.
These pieces concatenate without overlapping or cascading substitutions.
Rules and words use abstract integer units, including zero as a unit name;
these integers have no claimed phonetic interpretation.

The inverse program builds a reachable graph indexed by surface position and
anticipated incoming prefix. Positive emissions advance the surface position.
An optional zero-emission internal edge moves from a nonempty anticipated
prefix to an empty one, so the graph remains acyclic. Dynamic programming
counts all **labelled lexical analyses**, with exact integers; a separate
bounded traversal provides examples. This count is not a count of translations
or a probability of a language. Distinct supplied rule IDs remain distinct.

Weak context overlap is checked before inverse compilation. The paper's
counterexample is renamed to abstract integer units and rejected. Independently,
direct analysis validation rejects its purported reading because a previously
consumed prefix cannot also satisfy the later retained context.

## Results and independent checks

| Check | Result |
|---|---:|
| Scientific correctness fixtures | 32 pass |
| Fixed binary-unit systems | 6 |
| All surfaces of lengths 0–4 per system | 31 |
| Independently compared inverse queries | 186 |
| Total analyses independently enumerated | 915 |
| Returned small witnesses individually checked | 877 |
| Queries with multiple analyses | 127 |
| Queries with no analysis | 28 |
| Queries with exactly one analysis | 31 |
| Deliberately censored graph queries | 3 |
| Natural-language/native queries | 0 |

The independent verifier imports neither the producer graph nor its emission
routine. It checks literal word decompositions by prefix-pruned enumeration
with the registered finite word-count bound `2*surface_length+2`. Nonoptional
internal rules emit at least one unit; there can be at most one zero-output
internal edge between positive emissions. A final lexical word adds at most
one final transition, giving the stated conservative bound. All enumerated
counts and every returned small witness agree. Counts exceeding the witness
cap retain an explicit truncation flag; 38 small analyses need not be returned
as witnesses because the exact totals are checked separately.

For optional-only lexicon `{0,00}` and 100 zero units, the independent recurrence
counts length-one/length-two compositions and agrees with the graph count:
573147844013817084101. All three retained witnesses were separately checked.
The state and edge cap controls return `CENSORED_GRAPH` with a null count;
they are not mislabeled as no solution or a unique answer. The separate
forward enumerator has an explicit analysis-list cap and a censored status.

Qualification CPU time was approximately 0.035 seconds, excluding guard startup;
the independent audit also completed locally. Both storage guards reported no
disk events. There were no failed builds, repaired outcomes, new downloads,
protected exposures, corpus changes, installs, GPU jobs or Azure resources.

## Scope and disposition

Code was frozen before tests and queries; outputs before the independent audit.
All preregistered checks pass. E724–726 remain closed with their original failures.
The source's full rule inventory, natural-language unit conversion, dictionary
provenance, unseen-language performance and unknown-key inference remain
unresolved. No Sanskrit/Indic/native hypothesis is strengthened by these
artificial results. Do not extend this fixed toy grid merely to accumulate
additional successful demonstrations.
