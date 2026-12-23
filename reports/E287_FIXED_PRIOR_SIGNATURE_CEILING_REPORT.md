_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E287: what a change of rule weights cannot repair

The independent audit PASSes. Two of four registered diagnostic predictions PASS, two FAIL: the proposal-family ceiling is 416 rather than at most405, and extra annotated rules raise it by only one rather than at least ten. The sufficient equivalence test finds substantially less unavoidable ambiguity than expected. This is answer-informed historical diagnosis, not decoding. [Protocol](../experiments/E287_fixed_prior_signature_ceiling_protocol.md); [validation](../results/E287/v1/validation.json).

## Fixed-prior exclusions

For every candidate word, the signature includes length, literal equality at every observed position and all spelling-rule availability at every original position. Identical signatures imply identical conditional writing likelihood for every valid rule-weight setting. Within that class, posterior ratios therefore follow the fixed dictionary priors. A sufficiently larger-prior competitor, or an equal-prior earlier lexical tie, can prevent the true original from being the selected mode. Positive wildcard support and original-word omissions remain fixed.

These are sufficient exclusions only. Different signatures may still be effectively or exactly indistinguishable; weights are shared across all cases and not chosen separately. The retained upper bounds can be loose and need not be achievable. They do not prove an optimizer, missing rules or the current source prior is adequate.

| Rule family | Outside support | Additional forced errors | Conservative correct ceiling | Abbreviated ceiling |
|---|---|---|---|---|
| BACKGROUND_ONLY | 83 | 21 | 396/500 | 143/181 |
| PROPOSAL_RULES | 83 | 1 | 416/500 | 163/181 |
| ORACLE_UNION | 83 | 0 | 417/500 | 164/181 |


E286 learned rules actually recover375 overall and122 abbreviated, below the proposal ceiling416/163. The gap of41 is merely not excluded by this test. It is not a promise that another fit can recover41 words. The background-only ceiling396/143 excludes21 supported originals; proposed rule availability refines its signature classes and removes20 of these sufficient exclusions. This is a representational distinction, not evidence that those20 cases were actually corrected.

## Audit and interpretation

The independent reference reconstructs full per-position transition eligibility tables and class membership without importing producer signature or bound code. Its exact rational dominance calculation uses a stricter17-machine-epsilon ratio allowance than the producer's converted16-epsilon bound; every classification agrees. It checks 404,652 candidate/family tables, 269,768 nested-partition word relations, all427 observation queries and1,500 case/family diagnostics. All1,000 existing background/proposal mode checks are consistent with the exclusions. Twelve scientific fixtures and nine summary groups pass; 33,853 prior unique hashes remain intact.


**Observation:** the inferred rule family already separates most supported originals under this sufficient test. **Inference:** adding annotated rule availability alone offers little improvement to this particular ceiling; it could still materially improve actual probabilities. Fixed dictionary support remains a demonstrated hard limit. **Next experiment:** qualify actual consumed-spelling counts in the sparse model, then compare proposal extraction with and without each unit's own rules. This probes whether existing proposals reinforce themselves through inference. Retain fixed learned weights, all units and all alternatives; freeze revised proposals before annotation assessment. This is not data cross-fitting, since existing weights were learned from the full training groups. No broad restart grid or native adoption follows from this result.

## Plain-language explanation

**Question.** Are wrong guesses unavoidable because the model cannot tell the possible words apart?

**Approach.** I looked for pairs the model treats exactly the same, whatever weights we give its rules. If it always prefers the wrong word through dictionary frequency, changing weights cannot fix that case.

**Findings.** The fallback model has21 such cases. Adding the inferred spellings reduces that count to one. Another83 originals are missing from the available word list.

**Limitations.** This check catches only one kind of failure. It cannot show that every remaining word can be recovered, or that the rules are correct. It uses the known historical answers for diagnosis and gives no Voynich reading.

**Next step.** Test whether a guessed abbreviation meaning biases the next round of guesses toward itself, even when another meaning may be better.
