_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E355: supplied historical opening word and spelling were incorrect

P1 PASS; P2 FAIL; P3 FAIL. Renewed inspection of the preserved Schulte reference gives **Oportet** for the first source word, rather than the old supplied **Aperta**, and **supper** rather than the standardized-looking **super** at position5. Positions2,3,4,6agree; position7remains UNKNOWN. The corrected candidate is explicitly incomplete, primed and an editorial witness, not original cipher plaintext truth.

## Source audit and versioning

Exactly one whole-page view of cached BSB Cod.icon.242a first transcriptrecto1r; no download, crop, enhancement, rotation, OCR, dictionary, alternate reference page or new cipher-key fit. Upper-right source notation refers to original1v. The target was the first seven word candidates of the lower paragraph, with location and a coarse raw box retained. Other visible source text was not added as a reference transcription. [Protocol](../experiments/E355_historical_supplied_reference_audit_protocol.md).

The audit was motivated by E354's enlarged round initial and possible motif-count discrepancy. It is outcome-motivated development, not an independent observer's discovery or blind decoding. The observer's source-backed literal judgements and uncertainties were frozen before exact comparison. Those certification flags describe this local reading judgement; they are not expert paleographic replication. Frozen v2 observations.

| Position | Old supplied word | New source candidate | Exact comparison |
|---|---|---|---|
|1|Aperta|Oportet|FAIL|
|2|in|in|PASS|
|3|anteriori|anteriori|PASS|
|4|parte|parte|PASS|
|5|super|supper|FAIL|
|6|fortem|fortem|PASS|
|7|lignum|lignorum, uncertain ending|UNKNOWN|

The double p is preserved as observed spelling; it is not silently regularized to familiar Latin. The best longer ending at position7does not qualify as a certified literal label and is not training truth. No complete seven-word reference is certified. A discrepancy on a supported word makes the all-seven exact-agreement prediction FAIL even though another position is UNKNOWN; uncertainty is not a match or an error-rate denominator.

All old E348/E354 words, observations, gates and unknowns are unchanged. E348 did not run a mapping calculation, so there is no numerical result to recompute or retrospective success to claim. The new candidate records source version, position, literal alternatives and uncertainty. It does not alter historical ink, unit boundaries or any native corpus.

## Correctness and preservation

Nine meaningful exact-comparison fixtures PASS: case/spelling retained, uncertified matches and alternatives refused, contradictory certification rejected, no input mutation, bounded distinct candidates, and FAIL/UNKNOWN propagation. A separate direct per-position oracle reconstructs the seven comparisons and aggregate predictions without the production comparison function. These checks verify comparison logic, not the source reading.

Original provider JPEG965,370bytes SHA25648695491c68a884e34a5573d945e93aa65ce4f8f98be26d8b6c255d61672b6d7, actual2383×3642. The first unfrozen observation JSON mistakenly recorded height3999. The freeze assertion caught it before any observation commit or comparison; v1and the exact assertion failure are retained. Geometry alone was corrected in v2, with the seven word observations unchanged and no additional view. The coarse box is an approximate location, not certified segmentation. This software metadata error was not a physical storage fault.


## Research consequence

Source transcription must be checked before using it as training truth or a cipher crib. The difference between Oportet and Aperta is substantial enough to corrupt a proposed letter map; silently dropping the second p would also change unit counts and repeated-shape constraints. Keep uncertain reference endings and below-word abbreviations separate. A supplied alphabet remains useful, but a complete historical reading pilot still requires physical support and a reliable source alignment. Integrate this failure and the negative native-model results into the next internal methods-paper edition before designing a larger reader.

## Plain-language explanation

**Question.** Did we copy the historical comparison's proposed reading correctly?

**Approach.** We checked all seven selected words on the preserved reference page and froze clear readings and uncertainty before comparing them with our old inputs.

**Findings.** Two old inputs were wrong: the opening word and the spelling with two p's. Another word's ending is still uncertain. The old failures remain preserved.

**Limitations.** This is a correction to our source record, not a decipherment. The reference itself is an editor's handwritten reading, and one observer checked it with prior exposure.

**Next step.** Carry the corrections and uncertainty into future protocols and the internal paper. Do not train on the incomplete phrase as though it were verified ground truth.
