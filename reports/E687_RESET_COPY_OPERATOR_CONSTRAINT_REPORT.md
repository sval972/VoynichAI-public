_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E687: a repeat sign does not automatically defeat repeated-word constraints

## Plain-language explanation

**Question.** Could a sign meaning “repeat the previous letter,” like one used
in the known Copiale cipher, explain away our earlier repeated-word obstacles?

**Approach.** Specify the rule exactly. Decoding starts fresh at each assumed
word; ordinary signs emit fixed nonempty letter groups; a copy sign repeats
the immediately preceding letter only when allowed. Prove what this implies,
check 249,984 small cases exhaustively, then apply only the resulting necessary
constraints to the existing manuscript training evidence.

**Findings.** If context resets at each word, a repeated block must still decode
as repeated identical blocks. A copy sign cannot begin a word with no previous
letter. Of 144 existing resource/bound/representation questions, 108 still fail
these necessary conditions and 36 pass weakly. Every case in the edge-permitting
cohort fails; half in the interior cohort fail. No full reading is fitted.

**Significance.** “It might use context” is too broad to settle the issue. This
particular contextual rule does not avoid the repetition constraint under a
fresh-word reset. Allowing context to carry across words changes the mathematics;
a preserved example demonstrates that difference. Future proposals must state
where their context starts and ends.

**Limitations.** The conclusion assumes transcription units, word boundaries,
fixed finite vocabularies and nonempty bounded outputs. Those assumptions are
not established historical facts about Voynich. An absent dictionary form is
not evidence against an entire language. Passing a weak test is not a shared
key or translation, and no actual sign is identified as a copy operator.

**Next step.** Investigate the explicitly different cross-boundary case and its
testable structural consequences, keeping boundary uncertainty visible. Do not
retune the closed vocabulary matrix or declare every contextual encoding ruled
out. Independent semantic evidence is still needed for a decipherment claim.

## Conditional family and proof

COPY0 resets memory to undefined at each hypothesized word. Each input unit
has either a fixed nonempty literal chunk of length1..L, or COPY_IMMEDIATE.
COPY is defined only if the immediately previous output character belongs to
a fixed eligible set S; it emits that character unchanged. S is arbitrary:
the proof selects neither a language nor a consonant inventory. Literal chunks
replace memory with their last character. Unknowns, nulls, alternate literal
values and other state are outside this particular contract.

**Lemma.** If nonempty block v is defined from reset, its reading is the same
from every incoming memory, with the same final memory. Consequently the
reading of v repeated e times is the reading of v repeated e times.

**Proof.** A reset-defined nonempty block cannot start with COPY: memory is
undefined. Its first unit must emit a fixed nonempty literal chunk, replacing
the incoming memory with a fixed last character. All subsequent literal/copy
steps are deterministic and therefore have identical outputs and final memory,
regardless of the original incoming memory. Every repetition of v has that
same reading. Induction on e gives the claim. Since each input unit emits
between1andLcharacters, the original reverse length bounds also hold. If v is
the primitive root of a source word with maximal exponent k, the output is a
kth power, so its maximal exponent is divisible by k. This is a necessary
condition, not equality of maximal exponents or a full decoding solution.

No novelty claim is made for this elementary observation. Exhaustive finite
checks support implementation correctness; the proof supplies the unbounded
conditional statement. Native segmentation, boundaries and historical rules
are not certified by either.

## Why the reset assumption matters

Let ordinary b emit B and ':' copy an immediately preceding B or C. Supply
incoming memory C. The block ':b' emits CB, but ':b:b' emits CBBB, **not CBCB**.
The first copy uses inherited C; the second uses the new B. Under undefined
word-reset memory, both inputs instead fail immediately. This is a verified
cross-boundary counterexample, not a proposed Voynich decipherment.

Arbitrary extra state also lies outside the lemma: a two-state device emitting
A, then B, then A for successive identical input units maps aaa to ABA rather
than a triple block. Erasing rules fall outside the nonerasing length bounds;
their mere presence does not by itself prove a way around every power constraint.

## Existing native evidence, with no new protected exposure

All 6,316 E671 type/witness/cohort records are preserved. Their EVA codepoints
and original formal-unit sequences produce 12,632 representation records in
eight inventories. Every underlying reference remains TRAIN. In all four
EVA inventories, the observed units never occurring initially are
`g, h, m, n, x`. These are only positional survivors for a required observed
COPY0 unit, not identified operators. In particular, EVA codepoints can be
parts of composite written signs; this does not establish physical letters.

The four formal-unit inventories give the same 12 positional survivors:
Their definitions remain those of the original scoped transcription converter,
without a new physical-glyph interpretation. Every excluded initial unit has
supporting type indices, occurrence counts and source references. No survivor
is selected using the user's Hebrew final-letter clue or any preferred theory.

Only E671's **collision-allowed reverse coverage** checks are transferred:

|Cohort|Necessary COPY0 exclusions|Weak feature passes|Total|
|---|---:|---:|---:|
|Conservative interior|36|36|72|
|Edge sensitivity|72|0|72|
|All registered cells|108|36|144|

Each cohort retains two witnesses, two representations, six fixed resources
and three bounds1/2/4. These dependent cells are not 144 independent historical
experiments. A failure is conditional on a resource, boundary/unit interpretation
and model; a pass ignores shared key content. The edge repeated-word obstruction
remains, without changing any word or dictionary. Old constant-map results are
unchanged. **No old UD/codeword capacity matching is transferred** to the stateful
reader, since that requires a separate property and proof.

## Verification and preservation

Twenty-two scientific fixtures pass. Exhaustive controls cover 1,344 fixed
models: two source units, fixed ABC chunks of lengths1/2, zero or one copy unit,
and all eight eligible sets. All 62 roots of lengths1–5 are repeated2/3/4times.
There are 224,640 defined and 25,344 undefined outcomes. Every defined reading
preserves block repetition and the declared length bounds; every undefined
root remains undefined at the same position in its repetitions.

An independent nearest-preceding-literal implementation reproduces all 249,984
questions, additionally checking all three supplied incoming ABC memories for
every defined control root. It verifies all 12,632 native unit/reference rows,
all initial-position counts and TRAIN memberships, and all 144 original exact
coverage certificates/source bindings. It imports neither producer decoder nor
inventory function. Prior E671 source/formal-unit audits remain the basis for
the frozen source ledger; this is not fresh visual confirmation of writing.

Code, qualification, native output and audit stages are frozen in order. No
censor or logical repair occurs. CPU qualification/audit take about9seconds
each; native aggregation takes seconds. All physical storage guards are clean.
No native key search, new text/image/source, dictionary/representation rescue,

[Protocol](../experiments/E687_WORD_RESET_COPY_OPERATOR_PROTOCOL.md),
initial-unit inventories,
all coverage transfers,
cross-boundary counterexample,
[independent audit](../results/E687/v1/independent_audit.json).
