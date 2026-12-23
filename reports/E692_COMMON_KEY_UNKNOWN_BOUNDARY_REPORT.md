_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E692: a finite common-key reader can infer word breaks, with ambiguity explicit

## Plain-language explanation

**Question.** Can the program use one consistent key across a text even when
the ciphertext's gaps do not tell it where plaintext words begin and end?

**Approach.** Build a small exact solver. Each source sign always uses the same
action: emit a letter group, emit nothing, or copy the preceding letter. The
decoded stream must be divisible into words from a stated finite vocabulary.
Check every returned key, string and division against an independent program
that tries every possible key and word-boundary pattern.

**Findings.** All 1,024 small questions agree exactly with the exhaustive answers.
There are 245 unique-map cases, 323 multiple-map cases and 456 with no compatible
map. Fifteen cases have several maps producing the same text. Changing gap
annotations never changes continuous inference. A planted example recovers a
single intended small key even when the supplied gaps defeat word-aligned reading.

**Significance.** This gives us a checked tool for enforcing one key without
assuming that recorded gaps are plaintext word boundaries. It preserves key
ambiguity and reading ambiguity separately. It also demonstrates a warning:
with the wrong vocabulary, a different key can become uniquely compatible.

**Limitations.** These are small artificial finite questions, not historical
texts or Voynich readings. Counts of unique solutions are not key-recovery
rates. The vocabulary, allowed actions, observed alphabet and optional literal-
distinctness rule are supplied assumptions. Real dictionary coverage and source
units remain unresolved. No language, meaning or native key is identified.

**Next step.** Register a bounded known-source transfer with mechanical encoding,
hidden key/word divisions, a fixed vocabulary and explicit missing-word controls.
Keep actual native text out of the new solver until those capabilities and
limits are understood. Do not use a favorable unique fit as proof of a reading.

## Defined control language and common key

The input is an explicit ordered list of opaque source units, a finite action
domain for every observed unit, a fixed set of nonempty dictionary strings,
and a copy-eligibility set. No teacher key, target string or generation seed
enters the search function, which performs no file/network reads.

A source unit's action is assigned on first occurrence and reused thereafter.
LITERAL emits a nonempty chunk; NULL emits epsilon and preserves decoder memory;
COPY repeats an eligible immediate previous output character. Initial memory
is undefined. Optional nonempty-literal distinctness is explicit; it does not
imply unique decipherability, and multiple NULL/COPY roles remain permitted.

The output language is W+, a concatenation of one or more complete vocabulary
words. A word trie permits terminal-to-root epsilon transitions while retaining
terminal states for prefix-related longer words. Boundaries can occur inside
a literal chunk. They emit no character and do not reset letter memory. This
is a defined letter-view model, distinct from Copiale's literal-space instruction.
All-null output is not W+ and is retained as an incompatible case.

All compatible observed-unit maps are enumerated. Equal output strings are
deduplicated separately from maps and lexical segmentations. Exact segmentation
counts and up to two boundary witnesses accompany every map; decoded action
paths retain source positions, domain choices and memory updates. Domains for
unobserved units are rejected rather than creating hidden padding uncertainty.
Uniqueness is therefore explicitly scoped to this observed finite input/model.

## Complete finite results

|Base question outcome|Count|
|---|---:|
|No compatible observed map|456|
|Exactly one compatible observed map|245|
|Multiple compatible observed maps|323|
|All base questions|1,024|

The separate reading counts are 456 without a string, 260 with exactly one
distinct string and 308 with multiple strings. Fifteen unique-string cases have
multiple maps. Across the base questions, 2,071 maps are compatible; 468 also
meet the stricter cipher-gap comparator. These are model-compatibility counts,
not a sample of true historical keys or accuracy estimates.

Every base question is repeated with gaps after every source position. The
continuous maps, strings, segmentation certificates and search counters remain
identical; the aligned comparator can change. The 1,024 alternate annotations
are dependent checks of the same questions, not additional independent evidence.
The independent oracle checks all 19,582 base full assignments and 9,753 distinct
decoded strings, using boundary bitmasks rather than the producer trie/search.

## Fixed examples and negative controls

With source stream abbab, candidate single-letter values A/B, explicit literal
distinctness and vocabulary {AB, ABB}, the unique map is a→A, b→B. The output
is ABBAB, segmented ABB|AB. A cipher gap after the first unit gives a|bbab;
neither group is a whole vocabulary word, so the aligned comparator fails.
Moving the gap after the third unit admits the same key in the comparator.
Continuous inference is unchanged.

Omitting ABB leaves {AB}, which excludes that known constructed teacher.
Supplying {BA, BAA} instead yields the unique opposite map a→B, b→A, output
BAABA = BAA|BA. This is a deliberately specified artificial false-unique control,
not dictionary tuning after a historical result. Both examples reinforce the
dependence of uniqueness on lexical coverage and assumptions.

Other retained examples show two different NULL/literal maps yielding one
string, ambiguity between word segmentations, a boundary inside one literal
chunk, a legal NULL+COPY path, and a repeated source unit that cannot change
its value at the next occurrence merely to obtain a word. Eleven already
specified fixtures are materialized with full outputs for inspection.

## Correctness and resource limits

Thirty-eight scientific fixtures pass. The 1,024 seeded finite questions use
up to three source units, finite literal/NULL/COPY domains, several fixed small
vocabularies, copy eligibility and both literal-distinctness settings. The
independent auditor enumerates full maps, decodes directly and tries every
word-boundary bitmask; it imports no producer trie, search or segmentation code.
All action paths, segmentation counts/witnesses, equal-string classes and
aligned-map sets reproduce. The aligned set is independently computed before
continuous-language filtering and is always a subset of continuous solutions.

The fixed per-question node cap is one million. A cap returns CENSORED with
found maps and an unexplored frontier, never a unique/empty assertion. Two
intentional fixture censors verify this, including a stop after one map is found
while another remains unexplored. All 1,024 main questions complete within the
cap; there is no phase or artifact censor. Prefix-language pruning has no
independent-key relaxation: repeated source units always reuse the same action.

Code and outputs freeze before audit. Qualification and full audit take about
historical/source/native/protected text or image, language-model fitting, GPU,

[Protocol](../experiments/E692_JOINT_KEY_WORD_SEGMENTATION_PROTOCOL.md),
all qualification questions,
fixed examples,
[independent audit](../results/E692/v1/independent_audit.json).
