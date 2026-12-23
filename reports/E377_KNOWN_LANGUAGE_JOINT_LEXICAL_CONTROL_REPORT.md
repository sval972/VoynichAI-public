# E377 — Strong supplied-vocabulary recovery, but false uniqueness after word omission

G1/G2/G3/G4 PASS; G5 FAIL. All128positive controls contain the true observed-character mapping in their complete solution sets;123have it uniquely, fiveare ambiguous. When one true word is removed, fiveof768control runs produce a unique wrong mapping and oneretains multiple wrong alternatives. A unique finite-dictionary solution is therefore not a trusted reading when source vocabulary may be missing. No native spelling or language ranking is computed here.

| Supplied source view | Fitting vocabulary types | Positive unique true /32 | Positive ambiguous /32 | Omission no-match /192 | Omission unique wrong /192 | Omission ambiguous /192 |
|---|---:|---:|---:|---:|---:|---:|
|AR_LETTERS|3211|31|1|191|1|0|
|EN_LETTERS|1112|31|1|192|0|0|
|HE_FINAL|2938|30|2|188|3|1|
|LA_EXPANDED|2554|31|1|191|1|0|

All896runs and independent relational joins finish COMPLETE, nonecensored. Omission totals are762no-match,5unique wrong and1ambiguous. The fivewrong runs arise from threeunderlying six-word cases: Arabic04,Hebrew12(threeomissions),Latin14. Reusing one case/related dictionaries does not provide fiveindependent discoveries or an estimated universal error rate. Zeroobserved English errors does not identify English or establish an open-set guarantee. The predeclared perview24/32unique-positive gate passes; the universal no-unique-wrong omission gate fails unchanged.

A concrete Latin example shows how apparent certainty can increase while correctness decreases. Case14's supplied words are abram,aram,amram,merear,mare,meam. With abram removed from the dictionary, a unique mapping returns auram for its cipher spelling and leaves the other fivewords unchanged. That alternative fits the truncated finite dictionary exactly but is wrong relative to the supplied generating key. The missing word was not restored, spelling repaired or true key used by the solver. No meaning of these words is needed to demonstrate the error.

The fourexisting E063fitting inventories retain all literal word types/counts and their original orthographic distinctions, including Hebrew final forms. Selected control words have lengths4–6; six-word sets deliberately maximize shared-character constraints under fixed greedy/random-seed selection. This is an outcome-informed short-length range resembling the existing native candidates, not independent native calibration; no native spelling/equality pattern enters selection. Related modern Bible representations and expanded Latin are not medieval medical lexicons or open-source language detectors. Counts/types are supplied vocabulary, not evidence that those languages underlie Voynich.

Each case uses a fixed injective Unicode substitution, constructed and separately frozen before solving. The solver sees only queries, declared fitting words and search caps; truth is checked later by the auditor. Public deterministic construction is not a blind human experiment. Results concern partial mappings over observed cipher characters, not recovery of unobserved full-alphabet assignments. Fixed frequency counts are preserved but do not choose a key; every admissible ordered mapping is retained. No-match excludes only this finite vocabulary/family and says nothing about missing words, more complex units or a historical language.

All24source-bound constructor/solver fixtures pass. The independent audit reconstructs exact fitting inventories,128deterministic source selections/encodings,768word omissions, allcomplete mapping sets and source-truth classifications using fixed-order relational joins without importing the production solver or constructor. It shares raw sources, declared rules and Python's RNG; it is not independent linguistic/paleographic evidence. Producer300.208s/independent arithmetic18.460s; guards303.390/21.478s, no physical storage faults.

Original constructorv1 passed24fixtures then refused unexpected additional E063source-view headers before creating any vocabulary/case/output directory. Original registration/helper/code/log/guard preserved. A separately frozen v2header projection selects only the original fourdeclared views before the unchanged inventory helper and independent replay. No word/count/source version, seed, key, decoder, cap or prediction changed. New v2cases were frozen before decoding. This implementation repair is not erased or described as fresh scientific confirmation.

No native/protected text/image, reserved natural readerCAL/FINAL, normalization/source replacement, new package/download, GPU, Azure, publication, contact or reset. E374recognition failure and E375diagnosis unchanged. The unregistered E378design written while the producer ran is preserved separately; later native feasibility requires its own binding to these failed absence outcomes. Scoped seal freshly checks frozen inputs and new artifacts and links prior manifests; no fresh complete historical byte revalidation is claimed.

## Plain-language explanation

**Question.** Can several scrambled words identify one shared alphabet, and can missing dictionary words create a misleading answer?

**Approach.** Make128known-language six-word examples, solve every consistent letter mapping, then repeat after removing one correct word at a time. Keep every alternative and check answers with a separate method.

**Findings.** The true mapping is present in every complete-vocabulary example and uniquely determined in123. But fiveword-removal runs produce one consistent answer that is wrong. One Latin example changes abram to auram while the other fivewords still fit.

**Limitations.** These are deliberately constructed examples with supplied languages and related vocabulary, not medieval manuscript translations. The wrong cases are dependent, and uniqueness does not prove that the true words are in our dictionary.

**Next step.** Separately test the sixfixed manuscript spellings under this narrow mapping family. Treat any solution as conditional and any failure as a finite-inventory result; neither establishes or excludes a historical language.
