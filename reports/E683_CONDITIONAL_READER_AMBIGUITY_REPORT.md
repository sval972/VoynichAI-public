# E683: a useful known-key control, with compatibility and uncertainty separated

## Plain-language explanation

**Question.** Does the source-qualified conditional caption key explain the
known cipher's answer, and how much can it read without choosing alternatives
using that answer?

**Approach.** Use the supplied79code relation and unchanged contextual reader.
Freeze all possible source-only readings, then compare their letter strings
with the older answer. Keep every incomplete line and disagreement. Also check
whether adding source alternatives removes earlier overconfident predictions.

**Findings.** Of1769body-line candidates,810remain incomplete and959have only
literal output paths.958of those959allow the published answer's letter string;
one does not.85lines have a single projected string before seeing the answer,
and all85match.874complete lines still have multiple possibilities.

**Significance.** The reading machinery now reproduces substantial known-cipher
structure using an explicitly supplied key and context, while showing where
it cannot decide. The15previously wrong singleton outputs become ambiguous
when the source's umlaut alternative is restored. That is a concrete warning
that apparent uniqueness can come from incomplete evidence.

**Limitations.** This is a supplied-key development control. It does not recover
that key, establish a Voynich language or provide a Voynich reading. Equality
uses a declared letter-only projection, excluding word spacing/case/punctuation.
Most compatible lines have alternatives; the reader has not selected a correct
sentence for those lines. The source caption view remains conditional.

**Next step.** Test whether a fixed language prior, trained only on earlier
pages of this known-German development source, can rank supplied alternatives
on later pages. Keep unknowns and the one source disagreement unchanged. Such
a test measures selection under a known key/language; Voynich still lacks those
established inputs. No caption/context/spelling rule is changed to force a fit.

## All registered rows

|Outcome|E680one-alias baseline|E683conditional caption key|
|---|---:|---:|
|Partial; abstain|1060|810|
|Fully literal compatible relation|580|958|
|Fully literal mismatch|129|1|
|Total|1769|1769|
|Source-only projected singletons|77|85|
|Singleton exact match|62|85|
|Singleton mismatch|15|0|

The singleton rows are subsets, not additional observations. In E683,874of959
complete lines admit multiple projected strings:873compatible and1mismatch.
No percentage that drops810uncertain lines is presented as overall reading
accuracy.958compatible means an answer exists among supplied paths, not that
an algorithm selected it without the answer.

All709previous fully literal semantic graphs are contained in the new graphs,
their literal-path counts do not decrease, and none loses complete eligibility.
All580previous compatible cases remain compatible.129old mismatches become
compatible;250old partial cases become complete(249compatible/1mismatch).
All810remaining partial cases remain in the evidence.

Source uniqueness changes are reported separately:62old singletons stay
singletons;15become multiple;23previous partial rows become singletons;227become
multiple.632old multiple rows remain multiple. Adding valid alternatives can
remove a false uniqueness claim even while improving source compatibility.
This is not evidence that any unknown native key has been uniquely determined.

## Residual mismatch, retained without repair

Row856(pair880,page51,older answer line941zero-based) has8literal paths and no
match. The first empty matching frontier is cipherposition3. Its first four
codes are c.,iot,d,colon, which the supplied relation reads L,I,P,repeatP.
The projected answer instead begins lipen. Thus the fixed repeat contract already
conflicts with the answer at that prefix, independent of later alternatives.

This is a post-result diagnostic of the preserved mismatch. No target letter
is inserted/deleted and no colon exception is introduced. Cipher transcription,
answer editing, alignment or a historical exception remain possible causes;
the current evidence does not choose one. No manuscript image was consulted
to resolve it. A disagreement with an editorial answer is not proof the key
or the entire cipher family is wrong.

## Declared source and implementation

The relation is bound to E682's typed conditional black-caption instruction
manifest. Sourcevalues/glyphreferences, original strictfailures2/17/23and all
white operations remain preserved. There is one qualified cross-font alias.
All74860cipherfields/136types are unchanged. The source loop uses the same
immediate-consonant repeat, literalspaces, alternatives and unknown-reset rule.
Any reachable unknown makes the line partial. No key/rule/normalization/word
boundary choice is fitted against this evaluation.

The parameterized pure job interface requires an explicit view, relation role,
key cardinality and row count. Source construction accepts no answer argument
and performs no file access. A separate evaluation invocation verifies the
source-output freeze first. Conditional manifest/policy/hash accompany outputs.
The actual relation contains existing AplusÄforfem, ÜforgrlandÖforno; no old
supplied value is removed. Output projection remains LETTER_LITERAL_FOLD_V1.

## Qualification and independent audit

Sixteen pipeline fixtures and1024seed683source-free cases pass independent
small-path checks over2962paths. They exercise explicit configuration/roles,
sourcecase and unknowns, exact pair identities, source immutability, partial
censors and separate source/evaluation phases. The unchanged reader's original
2048controls are also freshly replayed.

Independent code imports neither producer reader/job nor matcher. It verifies
allsource/target bytes, sourcefields,82724lattice arcs, projection summaries,
pathcounts and successful matchcertificates. Total-path versus one-reference
intersection independently checks source-only uniqueness. All1769baseline
records, semantic-arc containment, eligibility and uniqueness/outcome transitions
reproduce. P1pathretention/P2ambiguityaccounting/P3source-only additions pass.

All sourceoutputs were frozen before this experiment's target evaluation;
outputs precede audit. Entire authentic work remains exposed DEVELOPMENT,
with no blind-discovery or held-out manuscript claim. All CPUstages finish in
seconds without logical repair/censor and with clean physical storage guards.
No new source/image/crop, nativeprotected exposure, LM/training/GPU/Azure,
installation, contact/publication or reset. Caption construction stays closed.

[Protocol](../experiments/E683_CONDITIONAL_CAPTION_READER_PROTOCOL.md),
all comparisons,
paired ambiguity transitions,
all singleton predictions,
residual mismatch,
[independent audit](../results/E683/v1/independent_audit.json).
