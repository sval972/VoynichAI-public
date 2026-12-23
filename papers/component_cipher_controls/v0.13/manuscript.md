# Sources, statistical preference and boundary assumptions in decipherment experiments

## Conditional controls for Voynich transcription research

Internal methods addendum v0.13. **Unsubmitted and unpublished.** Prepared within
VoynichAI; human authorship/responsibility and external scholarly review remain
unresolved. This edition preserves every inherited v0.12 claim definition and
all earlier paper versions. No manuscript language, intended key, sounds,
meanings or decipherment is established. [Exact claim ledger](claim_table.md).

## Plain-language explanation

**Question.** When a program finds a possible or very convincing reading, what
would make that a real decipherment rather than a consequence of its assumptions?

**Approach.** Use a known cipher to test our reading machinery, then examine
what repeated-word tests actually assume. Separate a supplied key from a
recovered key, a possible reading from a selected reading, and a statistical
favorite from independent evidence of meaning. Test word boundaries using
unchanged known text, rather than assuming that manuscript spaces must mark
plaintext words.

**Findings.** Given an edition-based key and known German training material,
the context model selects 220 (C1102) exact later-page lines but also 77 (C1103)
wrong ones. Some mistakes have very strong model preference. Its character
error is only 0.76% (D002) on complete lines, yet its exact coverage across all
later lines is 41.4% (D003), because incomplete lines remain unanswered. Meanwhile,
repeated-letter patterns missing as whole reference words occur inside longer
words or across ordinary recorded spaces. That changes which necessary tests
can exclude a model.

**Limitations.** This is exposed development research. The known cipher's key
and language were supplied; the Voynich script still lacks those established
inputs. Pattern matches in a long reference text do not connect into a common
key or explain a sentence. Transcription, dictionary coverage, edited answers,
boundary interpretation and source accuracy remain uncertain. These experiments
are not independent historical confirmation and do not identify a language.

**Next step.** Require a common decoding rule across continuous text and qualify
it on known controls where ciphertext gaps need not equal plaintext word gaps.
Keep independent source/semantic evidence as a separate requirement. Preserve
uncertainty rather than choosing convenient words or increasing flexibility
until a fluent-looking interpretation appears.

## Abstract

We report a retrospective series of conditional decipherment controls combining
edition-based source reconstruction, exact finite-state reading, rational
language-prior selection and repeated-block necessities. A known deciphered
cipher supports substantial source compatibility under an explicitly supplied
relation, while also exposing one retained source disagreement and mistakes
that remain unique under a fixed language prior. Distinct-string uncertainty
avoids counting duplicate decoding paths as separate texts, but is not calibrated
historical truth. Conditional proofs distinguish immediate-copy operators with
word-reset memory, carried memory, null output and multiple operator roles.
The resulting finite-resource exclusions depend on a nonempty whole-plaintext-
word contract. A complete known-source boundary stress test reproduces those
whole-word results while admitting all retained repeated-type features as
within-word or whitespace-crossing windows. These findings constrain inference
and evidence handling; they provide neither a Voynich key nor a translation.

## Scope and relation to earlier work

The [v0.12 addendum](../v0.12/manuscript.md) distinguishes a finite word fit,
failure of a selected key/cylinder, a certified restricted exclusion and an
unresolved broader family. Its claim definitions and negative/unfinished
outcomes are preserved, not promoted into recovery. The current note adds
source-qualified authentic controls and a precise examination of boundaries.
All quantitative displays below trace to frozen, completed project audits.

The known-cipher source is Knight, Megyesi and Schaefer's *The Copiale Cipher*,
with retained transcription and edited German answer files. Its documentary
table, source-code conventions and contextual repeat instruction motivate the
control; they are not evidence that Voynich uses the same mechanism. Source
chronology, item-level rights and transcription accuracy have separate limits.
We do not infer historical ink/glyph identity merely from font names or Unicode.

Elementary facts about finite constraints, string powers and deterministic
transducers are not claimed as novel. The empirical source audits, exact control
comparisons and explicit assumption failures may support a methods contribution,
but novelty and independent scholarly assessment are unresolved. We do not claim
external replication or a first decipherment result.

## A supplied relation: compatibility is not a selected reading

The conditional Copiale relation is reconstructed from documentary source
instructions, a declared nominal black-caption channel and one exact embedded-
font-program alias. Original strict caption failures and white operations remain
in the source record. This channel is an assumption, not a claim that white
marks are physically invisible or that a historical glyph equivalence is proven.
The contextual reader retains alternatives and propagates unknown output.

|Source-reading outcome|Body-line candidates|
|---|---:|
|All retained candidates|1,769 (C1093)|
|Incomplete; abstain|810 (C1094)|
|Fully literal output relation|959 (C1138)|
|Compatible with edited answer|958 (C1095)|
|Complete relation disagreement|1 (C1096)|
|Source-only singleton projected strings|85 (C1097)|

Compatibility means the edited answer occurs among allowed paths; it does not
mean the reader selected that path. The singleton row is a subset, not additional
data. All source-only singletons match this development edition. When the
documentary alternatives are restored, 15 (C1098) previously wrong singleton
strings become ambiguous. Removing false certainty is useful even when it does
not supply a new unique answer.

The retained page-51 disagreement begins LIPP under the fixed repeat instruction
where the edited answer begins LIPEN. It is not repaired. Transcription, editing,
alignment and a historical exception remain possible explanations; the experiment
does not choose one. Earlier count-based necessity tests already exclude the
joint constant-chunk/recorded-unit/paired-line contract, not all historical ciphers.

## Frozen priors: unique optimum is not historical truth

Two fixed character priors are trained only on earlier answer pages: U0 uses
individual-character counts and M2 the previous two characters. Both have the
same rational pseudocount, source/training-defined alphabet and explicit line-end
probability. Exact dynamic programming ranks legal projected strings without
beam pruning, length-score tuning or answer-based tie breaking. Literal spaces
remain in cipher memory even when projected away from the language model.

Predictions freeze before later-page scoring. MODELTRAIN/MODELPROBE describes
algorithmic input isolation inside a designer-exposed DEVELOPMENT work; it is
not new blind validation. No native protected corpus enters these controls.

|Fixed later-page result|U0|M2|
|---|---:|---:|
|Exact selected line|173 (C1100)|220 (C1102)|
|Wrong selected line|124 (C1101)|77 (C1103)|
|Incomplete line; abstain|234 (C1104)|234 (C1104)|

The common all-line denominator is 531 (C1099). The complete subset has
297 (C1105) lines and 11,725 (C1106) reference characters. U0 makes 166 (C1107) character
edits, M2 89 (C1108). Their conditional character errors are 1.42% (D001) and
0.76% (D002). M2's exact fraction within complete lines is 74.1% (D004); its all-line
exact coverage is 41.4% (D003). These denominators measure different properties.
Neither conditional character accuracy nor exact complete-line accuracy is
overall manuscript reading accuracy.

For uncertainty, sum prior probabilities over **distinct projected strings**
in the supplied finite language. Epsilon determinization prevents duplicate
source paths from inflating the denominator. The favorite's share of that mass
is a conditional preference under this relation/prior, not a calibrated posterior
probability of historical truth. Missing alternatives and source uncertainty
are not modeled by that ratio.

|Fixed M2 preference diagnostic|Probe lines|
|---|---:|
|Exact selections at the preregistered 99% threshold|57 (C1110)|
|Wrong selections at that threshold|2 (C1109)|
|Exact selections at the preregistered 99.9% threshold|43 (C1111)|
|Already source-singleton lines among the stricter selections|32 (C1112)|

The high-preference errors change an umlaut in each preserved full line. No
spelling correction or model retuning follows. The stricter threshold's lack
of observed errors does not establish a guarantee, particularly when many
accepted strings were already unique under the supplied source relation.
No confidence threshold is chosen for native deployment from these results.

## Conditional repeated-block necessities

For a constant nonerasing word map, a source block repeated e times maps to an
e-th power. This preserves divisibility of maximal exponent, not necessarily
equality; a morphism may create additional repetition. A finite vocabulary's
missing feature can exclude a precise contract without excluding a language.

An immediate-copy instruction does not automatically remove this constraint.
With undefined memory reset at each word, any defined nonempty block starts
with a literal unit. Its first literal output erases incoming memory, so every
repetition has the same reading and final state. Word-reset copy therefore
retains the power necessity under nonempty bounded literals.

Carried memory changes the first block. Consider fixed NULL/COPY/LITERAL roles:
NULL emits epsilon and preserves memory; COPY emits the immediate previous
eligible character; LITERAL emits a nonempty fixed chunk of length at most L.
Within block v, let k count COPY positions, t count LITERAL positions, and r
count COPY outputs before the first LITERAL while skipping NULLs. If t is
positive, the first block is q^r T and later blocks are c^r T, where T is
nonempty and c=T[-1]. Thus a necessary output form is

`q^r T (T[-1]^r T)^(e-1)`, with `k+t <= block length <= k+L*t`.

If t is zero, output is one incoming character repeated e*k times, including
epsilon if k is also zero. NULLs alone do not destroy repeated-block structure.
The formula follows because the first nonempty literal removes dependence on
incoming memory, while preceding COPY outputs can depend on it. An eligible-set
constraint, repeated literal values and a continuous predecessor chain can only
further restrict these permissive word-local shapes.

The source-free qualification has 1,080,000 (C1113) teacher questions: 845,424 (C1114) defined
and 234,576 (C1115) undefined. Defined results include 48,384 (C1116) empty outputs, retained
explicitly. Separate nearest-nonempty-literal and block-wise oracles check the
reader and shape predicates. These finite checks verify implementations; the
argument above supplies the conditional general statement.

## Fixed whole-word resources and the role quantifier

Use the unchanged conservative interior and separate edge-sensitivity evidence,
both transcription witnesses and original EVA/formal unit conventions. They
are recorded-unit interpretations, not proven physical alphabets. Each distinct
unit in a repeated root receives every NULL/COPY/LITERAL role assignment.
Incoming memory and roles may vary independently between words as a necessary
relaxation. A true global reading would need a single consistent assignment.

There are 3,888 (C1117) role questions, 432 (C1118) existential word unions and
144 (C1119) resource/family cells. A cell fails only if some retained word has
no neighbor under **any** of its role assignments. One failed role does not
exclude the broader family. All-null roles remain explicit; no native word is
deleted as a null word to obtain a pass. Unique-decipherability capacity tests
from constant codeword models are not transferred without a separate proof.

|Nullable/copy whole-word result|Cells|
|---|---:|
|Edge-sensitivity exclusions|72 (C1120)|
|Interior exclusions|16 (C1121)|
|Interior weak passes|56 (C1122)|

All edge cells retain the triple-block obstruction. Passing cells omit primitive
words, literal key contents, global role consistency and semantics. The finite
reference vocabularies are incomplete. The word-preserving contract is a joint
assumption about boundaries and resources, not a historical conclusion. Closed
tests remain closed without further role, bound, dictionary or cohort sweeps.

## A known-source test of the boundary assumption

The medical source retains 363,618 (C1123) word occurrences, joined only over original
ASCII spaces/tabs into 53,644 (C1124) maximal runs containing 1,592,820 (C1125) characters.
Every source byte and unchanged word projection is checked. Punctuation,
line breaks, numbers and structural markers stop a run. No spelling repair,
new dictionary entry, target-word removal or normalization is introduced.

The complete scan covers 15,485,262 (C1126) window positions and retains 25,454 (C1127)
matching occurrences with exact word/gap/UTF8 byte origins. Matching occurrences
are 130 (C1128) whole words, 11,173 (C1129) intra-word fragments and 14,151 (C1130)
whitespace crossings. Feature definitions and lengths come from the already
frozen medical role questions; no favorable new length is added.

The fixed comparison has 72 (C1131) repeated-type questions and 24 (C1139)
group/bound cells. Results are:

|Source window interpretation|Supported repeated-type questions|Group/bound cells supporting all retained repeated types|
|---|---:|---:|
|Exactly one whole word|60 (C1132)|12 (C1135)|
|Intra-word fragment|72 (C1133)|24 (C1136)|
|Crosses recorded permitted whitespace|72 (C1134)|24 (C1137)|

The whole-word column reproduces every earlier medical word-union existence
result. The other columns answer more permissive questions and do not reverse
those exclusions. A first triple-character example occurs within فتتت; another
spans the literal source words وجفف and في. Neither is a translation assigned
to a native word. Ordinary boundaries can create a repeated fragment absent
as a complete vocabulary word. Source spelling accuracy remains unadjudicated.

Conversely, fragment availability supplies very weak positive evidence: a long
text contains many short shapes, and independent per-word choices may contradict
each other. The matching windows are not added to a native decoding vocabulary,
nor used to rank a language. A subsequent reader must constrain one key and a
coherent continuous output, rather than choose unrelated convenient windows.

## Reproducibility, limitations and research consequences

Major experimental families and predictions were registered before execution;
scientific code, declared inputs and outputs freeze in order. Independent
auditors reconstruct source counts, finite languages, exact optima, witness
paths, shape edges, existential unions and source windows through separate
implementations. Shared raw inputs, serialization, projection definitions and
image/font libraries are disclosed where applicable. Computational agreement
is not independent palaeographic, botanical or linguistic judgement.

The work is exposed DEVELOPMENT. Algorithmic probe isolation does not erase
prior designer observation. Native protected splits remain closed. Source-derived
conditional alternatives and unresolved edition disagreements stay explicit.
Raw bytes and all original code/results, including failed adapters, negative
findings, uncertain readings and computational censors from earlier work, are
preserved. No reset, new protected evaluation, external contact or publication
is part of this synthesis.

These results motivate controls that distinguish cipher gaps from plaintext
word boundaries and recover one common key across continuous text. Such models
need successful known-answer recovery, false-fit controls and explicit coverage
limits before native use. They do not replace independent semantic anchors:
no secure plant/calendar name, glyph sound or plaintext passage is established.
Generic model flexibility and a favorable score cannot supply that missing
evidence by themselves.

This internal paper is a methods synthesis, not a decipherment announcement.
Publication readiness still requires independent prior-art assessment, external
replication, source/item redistribution review, human authorship/responsibility
and appropriate linguistic/palaeographic scrutiny. No publication or researcher
contact is authorized by creating this local draft.

## Sources and reproducible project reports

Knight, Kevin, Beáta Megyesi and Christiane Schaefer. *The Copiale Cipher*.
[Primary paper](https://aclanthology.org/W11-1202.pdf). Documentary source for
the known-cipher control; historical dating and later edition statements remain
separate from the conditional computational tests.

- [Supplied conditional reader and retained disagreement](../../../reports/E683_CONDITIONAL_READER_AMBIGUITY_REPORT.md).
- [Frozen prior selection](../../../reports/E684_EXACT_PRIOR_SELECTION_REPORT.md).
- [Distinct-string uncertainty and character error](../../../reports/E685_UNCERTAINTY_AND_CHARACTER_ERROR_REPORT.md).
- [Word-reset copy proof and positional constraints](../../../reports/E687_RESET_COPY_OPERATOR_CONSTRAINT_REPORT.md).
- [Carried-memory copy shape controls](../../../reports/E688_CARRY_COPY_SHAPE_REPORT.md).
- [Nullable multi-copy hierarchy](../../../reports/E689_NULL_COPY_HIERARCHY_REPORT.md).
- [Known-source boundary stress](../../../reports/E690_SOURCE_WORD_BOUNDARY_STRESS_REPORT.md).

The exact claim ledger binds quantitative claims to selectors/hashes, not to
unwritten broad historical interpretations. All earlier paper editions remain
available and their original definitions/results remain unchanged.
