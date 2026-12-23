_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E690: whole-word exclusions do not transfer to arbitrary plaintext windows

## Plain-language explanation

**Question.** Were earlier repeated-word failures partly caused by requiring
each recorded manuscript word to match one complete reference word?

**Approach.** Keep the same medical source and all earlier results. Compare
three separate questions: does a required letter shape occur as a whole word,
inside a longer word, or across a recorded space between words? Join only
literal spaces/tabs; preserve exact words, byte positions, punctuation and
line breaks. Do not fit a key or turn the fragments into dictionary entries.

**Findings.** Whole-word support exactly reproduces the earlier medical result:
60 of 72 repeated-type questions have support, with the triple type accounting
for the missing 12. All 72 have weak shape support both inside words and across
whitespace. A concrete crossing example is the source's “وجفف في”: the last
two ف characters of the first word plus the first ف of the second form ففف.
That three-character fragment is not itself a whole source vocabulary word.

**Significance.** A whole-word dictionary failure does not exclude a language
or a continuous-text interpretation when cipher gaps and plaintext word gaps
may differ. The old results remain correct for their declared whole-word
contract. This experiment identifies why that contract needs independent
evidence rather than treating its failure as a broad language verdict.

**Limitations.** Finding a short pattern somewhere in a long text is weak.
The per-word role/letter choices are not connected into a common key, the
candidate windows need not be grammatical readings, and the cleaned source's
accuracy is not independently measured. No Arabic word or sound is assigned
to a Voynich sign. The result neither identifies Arabic nor deciphers anything.

**Next step.** Consolidate this hierarchy and the authentic cipher controls in
the internal methods paper. Future decoding tests should state and test their
boundary assumptions, enforce a common key across continuous text, and check
recovery on known controls before making native reading claims. Do not expand
the old dictionary using these windows or retune closed power/copy tests.

## Source-preserving construction

The source is the already retained JK009278 medical work, raw SHA256
`7cd5618a5ee2c8a195fa552a46d46da333803671fe21227585981323ef371862`,
3,702,592 bytes. The entire work remains EXTERNAL_DEVELOPMENT, with its
modern-edition/cleaning, source-accuracy and item-rights uncertainties unchanged.
All 763,320 E651 spans and all 363,618 E653 word projections are verified against
raw bytes. Every word is unchanged in the declared letter view; no normalization,
spelling repair, uncertain-character deletion or semantic extraction occurs.

Joining only recorded ASCII spaces/tabs gives 53,644 maximal runs containing
1,592,820 word characters and 309,974 retained gap references. Newlines,
punctuation, structural markers, numbers and other characters stop a run. The
source header and every original nonword span remain in the unchanged source
ledger. Runs are computational candidates, not certified historical prose.

The 28 required feature definitions are mechanically derived from E689's fixed
medical role questions before scanning. Their 14 window lengths range from2
to24characters, without extending old bounds. POWER, carry-transient and
homogeneous-copy features retain separate IDs. All-null/empty roles have no
nonempty source window. A window may satisfy several dependent features.

All **15,485,262 window positions** are classified by three disjoint strata.
The 25,454 matching occurrences consist of:

|Source stratum|Matching window occurrences|
|---|---:|
|Exactly one complete recorded word|130|
|Fragment within one word|11,173|
|Crosses a permitted recorded whitespace gap|14,151|
|All matching occurrences|25,454|

There are 46,575 feature matches because one window can satisfy multiple
features. Occurrences are not deduplicated into independent evidence. Complete
window-length/stratum denominator tables and the entire run ledger permit
regeneration of nonmatching windows; only matching windows are materialized.
Each match retains run and character offsets, all contributing source-word IDs,
exact per-piece UTF8 byte intervals and crossed whitespace byte intervals.

## Fixed-question comparison, without rewriting E689

Only the unchanged MED_AR_LETTERS_FULL_V1 source is used here. No other
language/resource is compared or ranked. Both native cohorts, both witnesses,
both representations and all three original bounds remain in the 72 medical
word questions. The independent role union remains a necessary relaxation.

|Source stratum|Repeated-type questions with feature support|Group/bound cells with support for every retained repeated type|
|---|---:|---:|
|Whole word|60/72|12/24|
|Intra-word fragment|72/72|24/24|
|Whitespace crossing|72/72|24/24|

The whole-word column reproduces **every** E689 medical word-union existence
result. Its 12 group/bound passes are the conservative interior cases; the
edge triple failure remains. Fragment/cross-gap results answer different,
more permissive questions and do not reverse the original exclusions.

The first retained three-character power witness inside a word is تتت within
فتتت, raw bytes[811313,811319), source span166387. The first such crossing
witness is ففف across وجفف and في, bytes[37423,37427) plus[37428,37430),
separated by the original one-byte space[37427,37428), spans7506/7508.
These are deterministic earliest source witnesses for that feature/stratum,
not chosen plant names, proposed translations or assigned native letter values.
No whole-word witness exists for that feature in this source. Source spelling
accuracy and any linguistic interpretation of these forms remain unadjudicated.

## Independent audit and limits

Twenty-five scientific fixtures and 1,024 seeded small cases pass, including
UTF8 origins, gap allowlists, structural/newline exclusions, exact whole-word
versus fragment/crossing classification, duplicate occurrences and feature
equivalence to the nullable shape predicates. The small-case auditor independently
enumerates 34,172 window positions and 5,957 matches using character-level
word labels and separate block tests.

The full audit independently reconstructs all source runs from retained spans,
checks every source byte/unchanged word projection, enumerates all 15,485,262
window positions, and reproduces all 25,454 matches, per-character byte origins,
feature counts, denominator tables and 72 word/24 group evaluations. It imports
no producer run/origin/feature/evaluation code. Raw source and old audited role
parameters are shared inputs; this is computational independence, not independent
historical or linguistic review.

All code, qualification, source input, source feature output and evaluation
stages freeze in order before the full audit. Source preparation takes about
30worker seconds, scanning49seconds and audit126seconds. There is no phase,
artifact or storage censor; all physical guards are clean. No protected native
text, new source/image, dictionary update, key/LM fitting, GPU, Azure, installation,

This bounded source-boundary stress test is **CLOSED**. Its windows are not an
expanded native decoding vocabulary. E687–689 and every earlier result remain
unchanged. No script language, sounds, meanings or decipherment is established.

[Protocol](../experiments/E690_SOURCE_BOUNDARY_STRESS_PROTOCOL.md),
all matching windows,
window denominators,
fixed-question outcomes,
first source witnesses,
[independent audit](../results/E690/v1/independent_audit.json).
