# E660: repeated blocks supply constraints that word lengths miss

## Plain-language explanation

**Question.** Can the fixed dictionaries cover the manuscript's repeated-word
patterns under a constant character-by-character expansion rule?

**Approach.** Analyze every retained word type, keeping its exact spelling and
formal unit sequence. If a word is three copies of one block, a constant
nonerasing code must produce three copies of the encoded block. Compare this
necessary repetition pattern together with word lengths, without choosing a
plant name, letter value or preferred language.

**Findings.** Forty-two of the62previously passing length-only cases now fail.
Only6distinct-word matchings and14collision-allowed coverage cases remain
possible under this stronger necessary test. The full medical dictionary still
passes the reverse-direction matching for ZL at bounds2and4in both views.
ITfails: dydydy has three copies of dy but no eligible triple-block form in
that fixed dictionary. Its literal-character view also lacks an eligible
double-block form long enough for eeoseeos.

**Significance.** This is a concrete additional constraint on an explicitly
defined rule/resource combination. It shows why fitting lengths alone is weak.
The small number of repeated forms can matter disproportionately, so their
source contexts and transcription uncertainty deserve checking before making
a stronger interpretation.

**Limitations.** A missing finite-dictionary form does not rule out Arabic,
another language or every character expansion mechanism. Repetition could
involve boundaries, abbreviations, marks, contextual rules or transcription
issues outside this model. The two retained transcription samples differ.
A pass still ignores root content, shared letter values, semantics and an
actual UDcode. It is not a translation or a probability of any language.

**Next step.** Audit the contexts of ALLretained repeated-word types and their
cross-transcription support, preserving the complete passages and eligibility
failures. Do not delete difficult types or change boundaries to rescue a fit.
Then move to fresh-source controls with honest new-word/coverage scoring.

## Exact word powers and the necessary relations

A word has maximal exponent e when it is e copies of its shortest primitive
root. A constant nonerasing map sends a source exponent e to an output whose
maximal exponent is divisible by e; it can create additional repetition.
For example distinct fixed-length UDcodes a->aba,b->bab send primitive ab to
(ab)^3. Requiring equal exponents would be an incorrect exclusion.

E(source letter->native) requires ell<=r<=L*ell and source exponent divides
native exponent. D(native unit->plain) requires r<=ell<=L*r and native exponent
divides source exponent. Dallows source-word reuse; DUadds UDand requires a
distinct-source matching. Correct codeword injectivity/UDdistinctions fromE659
remain. AtL1these relaxed divisibility graphs need not coincide; equality was
explicitly NOTassumed. Whole-word reversal leaves maximal exponent unchanged.

|Strict TRAIN view|Repeated word type|Maximal exponent|Occurrences|
|---|---|---:|---:|
|IT|strict-v1|alal|2|2|
|IT|strict-v1|amam|2|1|
|IT|strict-v1|arar|2|3|
|IT|strict-v1|dydy|2|2|
|IT|strict-v1|dydydy|3|2|
|IT|strict-v1|eeoseeos|2|1|
|IT|strict-v1|olol|2|5|
|IT|strict-v1|oror|2|1|
|ZL|strict-v1|arar|2|1|
|ZL|strict-v1|olol|2|2|
|ZL|strict-v1|sheshe|2|1|

These are3ZLtypes/4occurrences and8ITtypes/17occurrences. Both faithful
representations preserve exactly these repeated-type memberships/exponents;
the formal root/word LENGTHcan differ. All other original types remain in
the model; primitive words have exponent1. Arar is one member, not a semantic
Juniper crib or a language-specific discovery.

## Full medical comparator at maximum expansion4

|View|Native representation|Family|Necessary shortage|Types with NOeligible feature neighbor|
|---|---|---|---:|---|
|ZL|strict-v1|EVA_CODEPOINT|PLAIN_TO_NATIVE|3||
|ZL|strict-v1|EVA_CODEPOINT|NATIVE_TO_PLAIN_ALLOW_COLLISIONS|0||
|ZL|strict-v1|EVA_CODEPOINT|NATIVE_TO_PLAIN_WITH_UD|0||
|ZL|strict-v1|STA_FORMAL|PLAIN_TO_NATIVE|5||
|ZL|strict-v1|STA_FORMAL|NATIVE_TO_PLAIN_ALLOW_COLLISIONS|0||
|ZL|strict-v1|STA_FORMAL|NATIVE_TO_PLAIN_WITH_UD|0||
|IT|strict-v1|EVA_CODEPOINT|PLAIN_TO_NATIVE|3||
|IT|strict-v1|EVA_CODEPOINT|NATIVE_TO_PLAIN_ALLOW_COLLISIONS|2|dydydy, eeoseeos|
|IT|strict-v1|EVA_CODEPOINT|NATIVE_TO_PLAIN_WITH_UD|2|dydydy, eeoseeos|
|IT|strict-v1|STA_FORMAL|PLAIN_TO_NATIVE|7||
|IT|strict-v1|STA_FORMAL|NATIVE_TO_PLAIN_ALLOW_COLLISIONS|1|dydydy|
|IT|strict-v1|STA_FORMAL|NATIVE_TO_PLAIN_WITH_UD|1|dydydy|

A matching shortage can involve competing types even if every individual type
has a neighbor; it does not identify which tokens to exclude. No-neighbor
membership is explicit, not an error label. All216questions, including all
other resources/bounds and failed cases, are saved. Outcomes: Eall72excluded;
DU6passed/66excluded; D14passed/58excluded. These share resources/assumptions,
so no independent discovery counts, significance tests or language ranking.

## Qualification and complete replay

All13scientific fixtures,510binary roots,18360known morphism equations,
7350feature matchings and3675collision-coverage questions pass independent
literal/divisor and finite assignment checks. Full native/source ledgers
preserve11334type/representation rows and50861dictionary-type rows, each
source-bound. Every216integer/Hall/coverage certificate and no-neighbor type
membership independently verifies. All old length exclusions remain excluded,
and matching/coverage refinement, DU=>Dand monotonicity checks pass.
Code/qualification/input/output freeze at their declared stages.

Six monitored stages finish with no physical disk errors. Reuse exactE659
TRAIN membership and its already-prose-filtered eligible loci; no new native
text/images, protected exposure, normalization/word-boundary change, discarded
tokens, key search, GPU/Azure, download, publication/contact, reset or optical
extension. All source work remains DEVELOPMENT, not an independent holdout.

[Protocol](../experiments/E660_WORD_POWER_NECESSITY_PROTOCOL.md),
new exclusions and complete no-neighbor type sets,
independent audit.
