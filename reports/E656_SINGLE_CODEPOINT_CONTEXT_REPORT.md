_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E656: short tokens occur inside the retained prose records

## Plain-language explanation

**Question.** The previous length test found nine different one-character
manuscript token types but only six one-letter forms in the full medical
dictionary. Could the manuscript tokens simply be diagram labels or isolated
headings that should have been kept outside an ordinary-word model?

**Approach.** Check every occurrence in the exact two saved training datasets,
including the original complete passages, formatting codes, locations and
transcription source pointers. Keep all tokens and all disagreements.

**Findings.** ZL has53short-token occurrences and IT181. All are in records
coded P0, and most occur inside a multiword locus rather than at either end.
Thirty positions across28complete identical loci are corroborated under a
strict whole-passage agreement rule; these cover six short types d,n,o,r,s,y.
The two transcriptions each have nine types, but ZL has k where IT has m.
The nine types are not an identical agreed inventory.

**Significance.** We cannot explain away all nine as tokens found only on
diagrams: they occur inside the retained prose-format records. However, that
is a limited bookkeeping result. The dataset was ALREADY restricted to eligible
P0/P1prose loci with at least three tokens. This is not a new manuscript-wide
comparison of prose against diagrams, nor evidence that labels have no short
tokens. Source filtering explains the lack of label-format denominators.

**Limitations.** P0does not identify a real word or its meaning. A short token
could still represent an abbreviation, compact sign, mark, disputed gap or
transcription issue. Agreement between transcriptions is useful corroboration,
not independent physical handwriting verification. Their different retained
locus coverage prevents interpreting missing corroboration as an error.
The coincidental six corroborated types versus six medical one-letter forms
does not authorize deleting the other types or assigning the six a reading.

**Next step.** Preserve the failed fixed dictionary/encoder assumptions. Test
new-word prediction and source coverage on known controls, explicitly separating
a recovered map, an unassigned character and an incorrect assignment. A different
encoding direction requires its own registered test; no revised decoder is run
on a convenient subset here.

## Complete short-type inventory

Counts refer to literal Unicode-codepoint-length1strings, not a certified
one-glyph or one-letter inventory. First/interior/last refer to the original
locus token order. Paragraph-false remains unmarked/unknown.

|TRAIN view|Literal token|Occurrences|Loci|Physical TRAIN groups|First|Interior|Last|
|---|---|---:|---:|---:|---:|---:|---:|
|ZL|strict-v1|d|3|3|2|0|2|1|
|ZL|strict-v1|g|1|1|1|0|0|1|
|ZL|strict-v1|k|1|1|1|0|1|0|
|ZL|strict-v1|l|2|2|2|0|2|0|
|ZL|strict-v1|n|1|1|1|0|0|1|
|ZL|strict-v1|o|8|8|8|0|8|0|
|ZL|strict-v1|r|12|12|11|0|12|0|
|ZL|strict-v1|s|18|18|13|0|12|6|
|ZL|strict-v1|y|7|7|6|1|4|2|
|IT|strict-v1|d|7|7|5|0|3|4|
|IT|strict-v1|g|8|8|6|0|2|6|
|IT|strict-v1|l|15|14|4|0|14|1|
|IT|strict-v1|m|3|3|3|0|0|3|
|IT|strict-v1|n|2|2|2|0|0|2|
|IT|strict-v1|o|20|20|14|3|15|2|
|IT|strict-v1|r|31|30|19|1|28|2|
|IT|strict-v1|s|55|54|31|2|41|12|
|IT|strict-v1|y|40|40|24|12|19|9|

Whole-corpus position opportunities are ZL first682/interior4318/last682,
with short counts1/41/11, and IT1575/11101/1575with short18/122/41.
Only-token opportunities are zero by inherited eligibility; the schema and
fixtures retain that category. P0opportunities ZL5663/IT14214with53/181shorts;
P1opportunities19/37with no shorts. These are descriptive, not p-values,
language rankings, or a comparison of equivalent witness samples.

## Corroboration and source retention

All196union positions where either side is short are retained:30corroborated,
166blocked. Blocking reasons overlap: missing left locus135, full token lists
differ31, right token nonshort14, left token nonshort5, literals differ19,
missing left position3, missing right position1. Most blocked cases therefore
reflect the retained strict-view locus coverage, not a demonstrated misreading.

Corroborated occurrence counts by type: {'d': 1, 'n': 1, 'o': 4, 'r': 10, 's': 11, 'y': 3}.
Every corroboration requires identical full tokens, original page/physical
group, locus code, locator and index. No approximate or shifted matching.
Every source occurrence retains complete tokens/STA units/spans, paragraph
flags and original source hash/line pointers. Formal units are not physical
glyph truth; original sources and normalization policies remain unchanged.

## Verification and preserved failure

All14scientific fixtures pass. Independent direct source replay checks all
19,933E596token references, both complete type/locus memberships, all234short
occurrences, opportunity denominators,196pair decisions and all30corroborations.
Outputs freeze before the independent audit; it imports no counting producer.

directory had not been created. No source aggregation had started. Preserve
under a new guard, and bind the auditor's changed guard name in a separate
setup-repair freeze. Both completed guards contain no physical disk errors.
No token exceptions, key search, new image, protected text, GPU/Azure,
publication/contact or reset. E648/optical gates remain closed.

[Protocol](../experiments/E656_SINGLE_CODEPOINT_CONTEXT_AUDIT_PROTOCOL.md),
complete context summary,
independent audit.
