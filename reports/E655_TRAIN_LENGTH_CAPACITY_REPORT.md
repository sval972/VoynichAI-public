# E655: whole-TRAIN length capacity exposes a small short-token bottleneck

## Plain-language explanation

**Question.** Does each fixed dictionary contain enough words of suitable lengths
to explain all recorded training words under a letter-by-letter encoding rule?
Having enough words in total does not ensure enough short words.

**Approach.** Keep the two transcriptions separate. For each of six dictionaries,
try fixed rules in which a source letter produces1,2or4transcription codepoints
at most, and at least one. Assign distinct observed word types to different
dictionary word types by length only. This is a necessary test, not decoding.

**Findings.** All36fixed cases fail, each with a directly checked shortage.
The large medical dictionary nearly removes this obstacle: it has six one-letter
forms, while each training witness records nine distinct one-codepoint word
types. At least three types therefore fall outside that exact dictionary/rule
combination. The10,000token medical sample contains no one-letter forms and
needs at least nine exceptions under the2/4maximum-expansion conditions.

**Significance.** A larger dictionary alone does not make this whole-witness
model adequate. The short strings deserve an explicit role/representation check
before treating every separated token as an ordinary dictionary word. More key
search cannot repair the certified shortage without changing an assumption.

**Limitations.** A transcription codepoint is not a verified physical glyph or
plaintext letter. These rules exclude compact signs, ligatures, abbreviations,
null/erasure rules, contextual variants, different word boundaries and multiple
keys. The dictionaries are incomplete. This rejects specified models, not
Arabic, Hebrew, English, Latin, other languages or all alphabetic writing.

**Next step.** Audit all recorded one-codepoint TRAIN types and their source
contexts without deleting them or choosing three convenient exceptions. Keep
format roles separate from meanings. Use fresh source/prediction controls for
any revised encoding family; do not rescue the old model after its failure.

## Fixed assumptions and certificates

For a source-view word of length ell and a transcription word of length r,
the declared nonerasing character encoder requires ell<=r<=L*ell. One plaintext
word has one output; different cipher word types therefore require different
source word types, even when the encoder is noninjective or non-UD. Repeated
dictionary tokens do not increase type capacity.

The length graph relaxes letter identities/repeats, one shared code and all word
meaning. A complete integer matching would only pass this relaxation; for
example ABAB cannot encode to odd length under a constant code although its
length interval includes5. A failed matching supplies a subset of target length
bins with more demanded types than ALL eligible source types. Partial assignment
and shortage certify the exact maximum matching count independently of the
flow algorithm. The subset need not be smallest or unique.

The deficit is a lower bound on how many distinct observed types must lie outside
the unchanged fixed model; it does not identify which tokens are exceptions or
count transcription errors. A changed representation or encoder changes the
model, not the original observations. Whole-word reversal preserves lengths and
is not counted as a second test. Opposite encoder direction is a different model
and was not tested here.

|TRAIN witness|Fixed dictionary|Dictionary types|Deficit L1|Deficit L2|Deficit L4|One checked L4length-subset shortage|
|---|---|---:|---:|---:|---:|---|
|ZL|strict-v1|AR_LETTERS|3211|298|9|9|[1]: 9>0|
|ZL|strict-v1|EN_LETTERS|1112|817|811|811|[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]: 1921>1110|
|ZL|strict-v1|HE_FINAL|2938|666|9|9|[1]: 9>0|
|ZL|strict-v1|LA_EXPANDED|2554|144|144|144|[1, 2, 3, 4, 5, 6]: 1197>1053|
|ZL|strict-v1|MED_AR_LETTERS_FULL_V1|36948|3|3|3|[1]: 9>6|
|ZL|strict-v1|MED_AR_LETTERS_SYSTEMATIC10000_V1|4098|71|9|9|[1]: 9>0|
|IT|strict-v1|AR_LETTERS|3211|1415|533|533|[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]: 3744>3211|
|IT|strict-v1|EN_LETTERS|1112|2632|2632|2632|[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]: 3742>1110|
|IT|strict-v1|HE_FINAL|2938|1924|806|806|[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]: 3744>2938|
|IT|strict-v1|LA_EXPANDED|2554|1627|1627|1627|[1, 2, 3, 4, 5, 6, 7, 8]: 3442>1815|
|IT|strict-v1|MED_AR_LETTERS_FULL_V1|36948|3|3|3|[1]: 9>6|
|IT|strict-v1|MED_AR_LETTERS_SYSTEMATIC10000_V1|4098|887|9|9|[1]: 9>0|

Both witnesses have9single-codepoint types; this does not yet claim identical
readings or physical signs. For full medical source the L1/L2/L4deficit is3 in
each witness. This is a modest model limitation, not a decipherment breakthrough
or a need to throw out the entire research program. Larger shortfalls in other
resources include their smaller total type inventories.

All five old E596 total-capacity source/witness pairs remain excluded at every L
(15matrix cells). Another21cells fail by length despite adequate total count.
The36cells share dictionaries, witnesses and nested bounds; they are not36
independent language discoveries. No likelihood, significance test or rank.

## Source scope and verification

Exact frozen E596 exploratory TRAIN types/references: ZL1,923types/5,682tokens,
IT3,744types/14,251tokens, their original locus/group membership unchanged.
No witness merge, new normalization, protected text, image, name assignment or
new tokenization. Plaintext counts use exact E377views plus both E653medical
DEVELOPMENT resources. All occupied lengths/type counts are within registered
scope; no token is trimmed to achieve readiness. Existing active dictionaries
and earlier typed-primitive/renderer families are not silently replaced.

All3,675small multiset/bound questions and12scientific fixtures pass independent
injection enumeration and literal integer certificate checks. Source inputs and
all36questions freeze before matching. Independent TRAIN membership/Unicode
length recounts pass; every final assignment/deficient subset, old exclusion
and monotonicity across L independently verifies without the matching producer.
One unfrozen fixture initially had an extra parenthesis; its failure receipt
remains and syntax was corrected before code freeze/scientific outputs.

All six monitored stages finish cleanly, no physical disk errors. No cipher-key
search, profile decoder, GPU/Azure, publication/contact or reset. E648's native
decoder gate and closed optical budgets remain closed. Literal codepoint
assumptions here do not become a physical alphabet or an accepted mechanism.

[Protocol](../experiments/E655_TRAIN_LENGTH_CAPACITY_MATCHING_PROTOCOL.md),
matrix audit,
TRAIN exposure.
