_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E688: carrying context changes some readings, but the triple-block obstacle remains

## Plain-language explanation

**Question.** What if a repeat sign can copy a letter from the preceding word,
instead of starting fresh at every word?

**Approach.** Allow one fixed sign to copy the previous letter; other signs
emit fixed nonempty chunks. Give each word a freely chosen incoming letter,
which is more permissive than an actual continuous reading. Check every
possible operator unit against every retained repeated word and all six
unchanged reference vocabularies, without choosing a preferred language.

**Findings.** Carrying context can produce a first block different from later
blocks. That adds some possible dictionary shapes. Nevertheless, all 2,016
edge-view operator/resource/bound cases fail: the corroborated triple block
`dydydy` has no compatible whole-word neighbor. In the more conservative
interior view, 1,472 cases pass this weak repeated-word-only check and 544 fail.
No common key, actual predecessor letters or complete text is recovered.

**Significance.** The cross-word case is measurably different from word reset,
so we should not conflate them. Yet this particular extension still cannot
explain the retained triple word with the fixed whole-word resources. The
result helps narrow a precise mechanism contract rather than dismiss context
or a language generally.

**Limitations.** Word boundaries, transcription units, finite dictionaries and
nonempty outputs remain assumptions. Each case passes or fails under those
assumptions; no whole language or all historical ciphers are excluded. A weak
pass ignores primitive words and a shared decoding key. The paired witnesses,
overlapping cohorts and repeated parameter cells are dependent evidence.

**Next step.** Keep this completed nonerasing one-copy result. If investigating
null signs or several operator signs, define a separate finite mechanism and
necessary test first; do not alter these vocabularies or word boundaries to
make this result pass. Independent meanings and source-quality checks remain
necessary for an eventual decipherment.

## Conditional repeated-block formula

Let a source word consist of e copies of nonempty block v. One fixed observed
unit is COPY; every other unit emits a fixed literal chunk of length1..L.
COPY repeats the immediate previous output character when eligible. Incoming
memory may cross a word boundary. To obtain a necessary relaxation, this test
lets each word choose its incoming character independently, ignores eligibility
coupling, and never claims these choices form a continuous historical text.

Write n=|v|, k=the number of COPY units in v, and r=its initial COPY run. If
every unit is COPY, the output is a single repeated character of length e*n.
Otherwise the first block emits **q^r T**, where q is the incoming character
and T is the nonempty suffix emitted from the first literal onward. That first
literal replaces incoming memory, so T is fixed independently of q. The final
memory is c=T[-1]; every subsequent block emits **c^r T**. Thus the output must
have the form:

`q^r T (T[-1]^r T)^(e-1)`

Its block length d satisfies `n <= d <= (n-k)*L+k`. This only constrains shape
and length: it does not fit literal values, internal repeated-unit equalities,
an eligibility set or actual preceding words. If r=0 the output remains an
ordinary e-th power. If q differs from T[-1], it need not be one. The E687
example ':b:b', b→B with incoming C, yields CBBB and is correctly admitted.

## All candidates and denominators

The 24 proper-power type/witness/representation rows include all existing
interior `dydy, olol` and edge `alal, dydy, dydydy, olol` records. Every unit in
each full group's observed inventory is tested as COPY, plus a NONE_CONSTANT
baseline. **E687's no-word-initial filter is not reused:** it depended on reset.
All six E660 resources and bounds1/2/4 remain unchanged.

|Cohort|Excluded operator cells|Weak repeated-type passes|Total|
|---|---:|---:|---:|
|Interior|544|1,472|2,016|
|Edge sensitivity|2,016|0|2,016|
|All|2,560|1,472|4,032|

The cells contain 12,096 word-shape questions. Their 108 distinct mathematical
shape/resource queries are cached transparently, while all original questions
and every qualifying source-word row ID remain in the output. All 50,861
resource word records are retained. Every edge cell has an unsupported
`dydydy`; other types also supply some failures. The 144 NONE_CONSTANT cells
alone give 72 edge failures, and 56 interior weak passes/16 failures.

These counts are **not directly comparable** to E687's 144 full-type coverage
cells: this test adds an operator dimension and checks only proper-power types,
omitting primitive-word necessities. No higher pass count is called progress
toward a language identification or feasible key.

Sixty dependent cells admit at least one non-power resource neighbor. They all
trace to the single retained full medical form **فتتت** (source ledger row28977,
source_index19162), with first character followed by three identical characters.
This is an example of the shape relaxation: q=ف, T=ت gives فتتت. It is not an
assigned translation of a Voynich word, nor is its frequency, historical
interpretation or source accuracy established here. The same form appearing
under multiple bounds/operators/witnesses is one resource form, not sixty
independent discoveries. Its presence does not remove the edge triple failure.

## Correctness, audit and preserved pre-freeze mistake

Twenty-two fixtures pass. One initially written fixture had a seven-character
string where two three-character blocks were intended. The original test and
failure note are preserved; before code freeze it was corrected to CABBAB.
No algorithm, source, qualification grid or native result was changed.

The full 749,952 teacher questions cover all 1,344 earlier small maps, 62 roots,
three incoming characters and exponents2/3/4. All 693,216 defined outputs obey
the shape; 56,736 undefined outputs remain explicit. This demonstrates no false
exclusion of those known constructions, not sufficiency of the shape test.

Independent code compares equality of output blocks and their suffix/prefix
characters rather than constructing the producer's expected string. It
recomputes every teacher question, every native root/source reference, every
one of 108 neighbor languages by scanning all retained vocabulary records,
every zero certificate, and all 12,096 question/4,032 cell outcomes. It also
recomputes resource powers and baseline parity, importing no producer shape
predicate or decoder. Existing frozen source/representation provenance remains
the basis; this is not fresh physical-glyph confirmation.

All planned stages and independent audit finish, with no cap or state censor.
Qualification takes about23worker seconds, native analysis about1.9seconds,
and independent audit about21seconds. All physical storage guards are clean.
No new sources/images/protected exposure, dictionary expansion, key/meaning

[Protocol](../experiments/E688_CARRY_COPY_REPEATED_BLOCK_PROTOCOL.md),
all operator outcomes,
neighbor cache,
[independent audit](../results/E688/v1/independent_audit.json).
