_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E658: a unique dictionary reading can still be wrong

## Plain-language explanation

**Question.** Given a new artificial ciphertext word and one of our saved control
keys, how many possible dictionary readings remain? Does one answer mean it
is the correct answer?

**Approach.** Keep all67saved keys unchanged. Select32unused fitting-word
strings per key by a fixed hash rule, create their ciphertext with the known
generating key, and check the entire original dictionary. Allow unassigned
characters to take any legal consistent values; retain all possible candidates.

**Findings.** Across2144repeated key/word questions,1945have one correct
candidate,28have one wrong candidate,65are ambiguous including the truth,
3are ambiguous without the truth, and103have no candidate. These are known
control outcomes, not a Voynich decoding accuracy. In53cases, an apparently
unique result from looking only at already-assigned characters becomes
ambiguous when missing assignments are handled properly.

**Significance.** We now have a directly checked candidate-reading procedure
that can expose false certainty. Even a key that perfectly recovered all
characters present in its fitting examples can give a unique wrong reading
for another word:24of the28wrong-unique questions occur in that class.
Assignments to characters absent from the fitting text were not established
by the earlier observed-character score. This strengthens the requirement
for new predictions, coverage accounting and comparison with competing keys.

**Limitations.** Each result is conditional on ONEsaved partial key and ONE
finite dictionary. It does not exhaust all keys that fit the original examples.
Each candidate may require its own completion; we did not jointly decode the
32new words. These heavily explored development dictionaries and artificial
keys provide method evidence, not a language claim, historical cipher claim,
independent test or manuscript translation.

**Next step.** Close this saved-key diagnostic branch. Carry its uncertainty
and abstention rules forward into fresh known-source controls. Before launching
another native key search, separately test which representation and encoder
direction can even meet whole-corpus necessary constraints.

## All registered outcomes

|Old clue arm|Word questions|Unique correct|Unique wrong|Ambiguous includes truth|Ambiguous excludes truth|No candidate|
|---|---:|---:|---:|---:|---:|---:|
|A0|256|254|0|2|0|0|
|A1|608|555|8|19|1|25|
|A2|640|568|10|22|1|39|
|A3|640|568|10|22|1|39|

Arms contain different positive case sets; a pooled arm comparison is not a
matched causal estimate of clue benefit. A0/A1/A2/A3use0/1/2/4correct old word
identities. Queries and selected words repeat across arms/styles; no independence
or significance claim.

All62observed-recovered queries contribute1984questions:1865unique correct,
24unique wrong,53ambiguous including truth and42no candidate.
The3compatible-but-incomplete queries contribute96:54unique correct,6ambiguous
including truth,3ambiguous without truth,33no candidate.
The2contradicted queries contribute64:26unique correct,4unique wrong,
6ambiguous including truth,28no candidate.

The known FULLteacher key yields exactly one dictionary candidate in every
selected question. This does not establish global unique decodability of the
non-UDteacher codes: a finite dictionary and finite word sample need not include
a code ambiguity. PREFIX_MARKER_UDteacher uniqueness passes its frozen check.
There are no eligible Arabic saved positives; no medical new-work claim.

## Completeness and certificates

The candidate engine uses a bounded injective nonerasing constant code, maximum
codeword length2, original unit inventory and original atom alphabet. It preserves
every old binding, including assignments to unused fitting characters. Complete
word-partition processing plus sufficient global codeword capacity establishes
candidate existence or absence in the fixed saved cylinder. Censored processing
never permits a zero/unique claim. All2144questions finish without censorship.

Every candidate has one literal extension witness and a positive count of legal
full-map completions. The original partial map already witnesses the42old
fitting groups, so extending it preserves those equations. No UDconstraint,
truth repair, length-learning loop or arbitrary padding is introduced.

Independent per-unit LENGTH-vector and raw-slicing replay checks all dictionary
candidates, including545152unbound-word checks and2120positive extension
witnesses. All12scientific fixtures and162540finite candidate questions agree
with enumeration of all compatible full injective binary keys. Code/output
freezes precede the relevant evaluations/audits. Four physical storage guards
comfortably within the advance1–10minute/256MiB notice.

[Protocol](../experiments/E658_INVERSE_NEW_WORD_READING_PROTOCOL.md),
query summaries,
independent audit.

No new native text/image, downloads, GPU/Azure, publication/contact, reset or
failed-gate rescue. The saved-key interpretation/prediction branch is CLOSED;
these limitations now become requirements for subsequent independent research.
