_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E375 — Two forced errors coincide with major source-extent loss

D1/D2 PASS for this outcome-informed source diagnosis. At threshold100, supplied a's major-component width changes47→22, an exact25/47loss; c's height22→11, a1/2loss. Both satisfy the frozen20%conditional extent hypothesis. These are the two cases E374would wrongly identify if forced to choose; its refusal prevented accepted errors. E374's coverage gate remains FAIL, and no classifier is retuned or applied to words.

| Primary100refusal | Reference/query major dimensions | Reference/query pixels | Missing at cutoff | Still foreground in other same-owner components | Extent change≥20% |
|---|---|---:|---:|---:|---|
|a|47x24 /22x24|557/160|337|60|yes|
|c|35x22 /35x11|360/162|174|24|yes|
|d|23x44 /22x39|478/381|84|13|no|
|x|33x33 /33x29|416/329|79|8|no|

All23known identities at both100/160are retained. Original major components, shared/query-only pixels, reference-missing pixel fates, parent components/owners, exact dimension ratios and original E374scores are preserved for46records. The source-wide100foreground is a subset of130, which is a subset of160, as the unchanged grayscale cutoffs require. Every missing-reference pixel is classified disjointly as absent, still present in another same-owner component, another owner's component or unknown-owner component. The independent audit reconstructs all46records/1,883missing-reference pixel fates and exact source bounds, totals and outcomes without importing the production diagnostic.

The unchanged printed source's one-major-component-per-cell property did not mean all sign information was in that component. At100these four examples retain disconnected same-owner foreground that the operational template omits. The source records keep it; no threshold or old extraction is silently replaced. Direct darkness loss and fragmentation both occur. Bounding-box normalization responds to lost extent, but this conditional association does not establish its isolated causal contribution, prove all failure mechanisms, or prescribe a correct reconstruction. d/xalso refuse without the predicted large extent loss, so that diagnostic is not a universal explanation.


## Plain-language explanation

**Question.** Why did two known signs get the wrong top guess in our recognition test?

**Approach.** Track every original ink pixel through the fixed image cutoffs, including pieces too small to enter the main template. Check all23signs instead of reporting only the mistakes.

**Findings.** Large parts of two signs disappear or break into separate pieces at the darker cutoff. Their remaining shapes shrink enough to resemble other signs. The program correctly refused those weak guesses.

**Limitations.** This diagnoses a known printed control; it does not repair the recognizer or prove a general rule for handwriting. Some other refusals have different causes, and no manuscript word has been read.

**Next step.** Require explicit preservation of faint/separated strokes before a new physical recognition model. Separately develop exact joint lexical constraints so any proposed reading must explain several fixed manuscript spellings under one unchanged mapping, with missing vocabulary and ambiguity retained.
