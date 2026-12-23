# E659: encoding direction changes which length models remain possible

## Plain-language explanation

**Question.** Do the previous word-length failures also apply when one written
sign stands for several underlying letters, rather than the other way around?
Does the answer depend on how the transcription divides written components?

**Approach.** Keep every retained training word. Compare literal transcription
characters with the existing formal STAunits; neither is certified physical
letter segmentation. Test three explicitly different rule families and all six
fixed dictionaries at maximum expansions1,2and4.

**Findings.** All72plaintext-to-written length-matching cases fail, preserving
the original36character-view failures. In the reverse direction,18of72cases
pass a distinct-word length matching, while44of72pass the weaker test that
allows different written words to produce the same plaintext word.
The full medical dictionary passes the reverse distinct-word tests for both
witnesses and both representations at maximum expansion2or4. Several other
fixed cases pass too. No actual constant code has been found by this test.

**Significance.** The earlier failures do not rule out every character expansion
scheme. Direction and representation must be stated before interpreting an
exclusion. This is a useful narrowing of the mathematical problem, not an
Arabic identification or a decipherment breakthrough. More flexible rules can
pass a necessary test simply because it ignores much of the word structure.

**Limitations.** Dictionaries are finite/incomplete, the medical text is already
DEVELOPMENT, and formal STAunits are transcription conventions. Passing a
length assignment does not establish shared letter values, meaning, historical
plausibility or unique decodability. The216cells reuse witnesses/resources and
nested rules; they are not216independent language findings.

**Next step.** Add an independent necessary constraint from exact word
repetition: a constant nonerasing character map sends a repeated block to a
repeated block. Test the complete type inventories and all fixed resources,
with no selected exceptions or guessed plant names.

## Families and why type capacity differs

E(PLAIN_TO_NATIVE): source letter ->1..Lnative units. Necessary
ell<=r<=L*ell. Different observed words require different source words because
one source word has only one encoded output. This holds even if unit codes
are noninjective or non-UD.

D(NATIVE_TO_PLAIN_ALLOW_COLLISIONS): native unit ->1..Lplain characters.
Necessary r<=ell<=L*r. Different written sequences may yield the SAMEplaintext
word, so only existence of an eligible source length is required. For example,
a->x,b->xx maps aa and b to xx. The unit codes are distinct but non-UD;
unit-code injectivity does not justify counting two distinct dictionary words.

DU(NATIVE_TO_PLAIN_WITH_UD): the reverse map is additionally uniquely decodable,
so distinct written unit sequences need different plaintext word strings.
This permits a distinct-word matching necessity, but the length matcher does
not itself verify UD. A zero shortage below is merely a passed relaxation.

|TRAIN witness|Dictionary|E deficit EVA|E deficit STA|D unsupported EVA|D unsupported STA|DU deficit EVA|DU deficit STA|
|---|---|---:|---:|---:|---:|---:|---:|
|ZL|strict-v1|AR_LETTERS|9|22|6|0|289|0|
|ZL|strict-v1|EN_LETTERS|811|946|0|0|811|811|
|ZL|strict-v1|HE_FINAL|9|11|20|1|657|125|
|ZL|strict-v1|LA_EXPANDED|144|689|0|0|0|0|
|ZL|strict-v1|MED_AR_LETTERS_FULL_V1|3|5|0|0|0|0|
|ZL|strict-v1|MED_AR_LETTERS_SYSTEMATIC10000_V1|9|19|2|0|62|0|
|IT|strict-v1|AR_LETTERS|533|551|9|0|1406|533|
|IT|strict-v1|EN_LETTERS|2632|2703|0|0|2632|2632|
|IT|strict-v1|HE_FINAL|806|806|31|2|1915|1071|
|IT|strict-v1|LA_EXPANDED|1627|2188|0|0|1190|1190|
|IT|strict-v1|MED_AR_LETTERS_FULL_V1|3|7|0|0|0|0|
|IT|strict-v1|MED_AR_LETTERS_SYSTEMATIC10000_V1|9|52|2|0|878|0|

This table shows L4only; all216L1/L2/L4questions and certificates are retained.
E/DUdeficits are exact maximum length-bin matching shortages. Dcounts types
whose length has no eligible dictionary length, allowing reuse; it is not a
matching deficit. Numbers do not identify which tokens are errors.

STAhas11/ZLand13/ITone-unit word types, versus9each in literal codepoints.
This increases the E/full-medical deficit from3each to5/ZLand7/ITatL4.
Short formal units therefore do not automatically repair the earlier encoder.
In reverse DU, formal segmentation lets the fixed10000-token medical sample
pass for both witnesses atL2/L4, while its literal-character view still fails.
That dependence is a reason to preserve representation uncertainty.

## Verification and scope

Exact original type totals are1923ZLand3744IT, totaling5667.
All19933occurrence references and original TRAIN locus/group memberships replay;
every type has one consistent reversible formal unit sequence across its
occurrences. The inherited source selection is eligible P0/P1prose loci with
at least3tokens; not all manuscript tokens or diagram captions.
No source alphabet, parser, spacing policy, word boundary or dictionary changes.

All12fixtures,7350matching and3675collision-coverage questions pass independent
small injection enumeration and literal integer/Hall-neighbor checks.
Every216necessary result, source histogram, native representation ledger and
36EXACT E655reproductions verifies. DU=>Dcoverage, monotonicity with L and
E/DUequality atL1pass. No matching capacity is imposed on Dcollisions.

Six monitored stages finish cleanly with no physical disk errors. No key search,
new image/protected text, GPU/Azure, download, publication/contact or reset.
Original E648/optical closures remain; native necessary-test passes do not
authorize transferring a failed decoder.

[Protocol](../experiments/E659_DIRECTION_AND_REPRESENTATION_LENGTH_PROTOCOL.md),
all questions,
independent audit.
