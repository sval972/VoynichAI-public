# E689: nulls and several copy signs do not remove this whole-word resource obstacle

## Plain-language explanation

**Question.** Do the repeated-word failures disappear if signs can be silent,
or if several signs can copy the preceding letter?

**Approach.** Let each sign be silent, copy the previous letter, or emit a
fixed nonempty letter group. Test every role assignment for each retained
repeated word, allowing its incoming letter to be chosen freely. Keep the
same vocabularies and assumed whole-word correspondence. Exclude a case only
if a word fails under **every** assignment, not merely one unsuccessful choice.

**Findings.** All 72 edge-view resource/bound cases still fail, because the
retained triple word has no neighbor under any of these assignments. The
interior view has 56 weak passes and 16 failures. There are no passing word
cases that require nulls: wherever a neighbor exists, some non-null assignment
already supplies one. No text or key is recovered.

**Significance.** We have now checked a bounded family containing the ordinary,
null and immediate-copy variants, instead of treating “context” as an unlimited
explanation. This particular obstacle survives substantial flexibility. It
also highlights an assumption still needing evidence: whether a manuscript
space really corresponds to a whole plaintext word in a finite vocabulary.

**Limitations.** This is conditional on the recorded units, boundaries, finite
resources, output bound and immediate-copy/null rules. It does not reject a
language, every contextual cipher, null words, or a reading that crosses
plaintext word boundaries. Independent role choices are a permissive relaxation,
not a shared historical key. Weak passes omit primitive words and meanings.

**Next step.** Close this copy/null/word-power hierarchy. Examine word-preservation
as a separate evidence question using fixed known text and exact source contexts.
Do not change this matrix's resources, remove the difficult word, increase
bounds or fit additional roles until something looks like a translation.

## Family, conditional proof and quantifiers

Each distinct unit has one of three roles: NULL emits nothing and preserves
memory; COPY repeats the immediately preceding eligible character; LITERAL
emits a fixed nonempty chunk of length1..L. Any number of distinct NULL/COPY
units is allowed. Eligibility is fixed but not chosen as a language inventory.
For a necessary relaxation only, assignments and incoming memory are independent
between words; a true common key would have additional constraints.

For block v repeated e times, let k and t count COPY and LITERAL positions in
v. Let r count COPY outputs before the first LITERAL, skipping NULLs. If t>0,
that first literal removes dependence on incoming memory. The first block is
q^r T; subsequent blocks are T[-1]^r T, with T nonempty. The output therefore is

`q^r T (T[-1]^r T)^(e-1)`, with `k+t <= block length <= k+L*t`.

If t=0, every emitted character copies the unchanged incoming memory, so the
output is q repeated e*k times. If k=0 too, it is empty. NULLs do not by
themselves make repetition disappear. These statements establish necessary
shapes, not assignments of literal strings or actual predecessor characters.

Every retained primitive root has two distinct units. Its full three-role grid
contains nine assignments, including the all-null assignment. For each of 432
word/resource/bound questions, take the union of neighbors from all nine.
An aggregate family/resource/bound cell fails only when at least one retained
word has an empty union. This preserves the required existential quantifier
over roles, rather than mistaking one bad assignment for a family rejection.

The all-null role has an empty output and no nonempty dictionary neighbor. It
is retained in all 432 word questions; no manuscript word is removed or declared
meaningless. If a proposed mechanism allows entire cipher words to be null,
it is outside this retained nonempty-whole-word correspondence assumption.

## Complete registered matrix

|Cohort|Conditional exclusions|Weak proper-power passes|Total cells|
|---|---:|---:|---:|
|Conservative interior|16|56|72|
|Edge sensitivity|72|0|72|
|All|88|56|144|

Each cohort retains two witnesses, EVA/formal representations, six unchanged
resources and bounds1/2/4. There are 24 original type/witness/representation
targets, 3,888 role questions, 432 word unions and 144 family cells. Each of
252 distinct shape/resource questions is cached, with all 50,861 resource
word records and every qualifying source-row ID preserved. None of 432
supported-or-empty unions requires a null role to obtain its best available
nonempty support; this is a descriptive necessity, not proof that the manuscript
lacks nulls. Minimum-null statistics are defined only where support exists.

All edge failures include `dydydy`; the whole-word resources still supply no
allowed reading under any local role assignment. This is stronger flexibility
than a fixed global assignment, so its failure is a valid conditional obstruction.
Its success would remain weak: different words can use contradictory roles
or chunk values, and continuity, primitive-word coverage and meanings are absent.
Repeated cells and the two correlated witnesses are not independent language
trials. No probabilities are assigned to the surviving languages or families.

## Qualification and independent verification

Twenty-four scientific fixtures pass, including the distinction between one
failed role and an empty union of all roles. The fixed exhaustive teacher
grid has 1,000 models, 120 roots, three incoming characters and exponents2/3/4:
**1,080,000 questions**. All 845,424 defined outputs obey the shape, including
48,384 empty outputs. All 234,576 undefined-copy cases remain explicit.

The independent teacher uses the nearest earlier nonempty literal rather than
the producer memory reader. Its independent shape predicate compares separate
blocks and their prefixes/suffixes, not the producer's constructed expected
string. The full audit recomputes all teacher questions, all role grids and
parameters, each of 252 source neighbor languages, every edge/zero/word union,
all 144 family cells, and every aggregate. It imports no producer nullable
reader, shape predicate or union function. Source powers and TRAIN memberships
are independently checked against the frozen earlier source ledgers; no fresh
visual writing-unit certification is implied.

Code, qualification, native input and native output stages freeze in order;
audit code follows frozen outputs. All stages complete without a censor or
logical repair. Qualification takes about37worker seconds, native evaluation
about1.1seconds and audit about33seconds. Physical storage guards are clean.
No new protected/source/image exposure, vocabulary expansion, boundary repair,
LM/key fitting, GPU, Azure, installation, contact, publication or reset.

This bounded hierarchy is **CLOSED**. Its original outcomes and conditional
scope remain unchanged in any later boundary or semantic investigation.

[Protocol](../experiments/E689_NULL_COPY_ROLE_RELAXATION_PROTOCOL.md),
all word unions,
all family outcomes,
[independent audit](../results/E689/v1/independent_audit.json).
