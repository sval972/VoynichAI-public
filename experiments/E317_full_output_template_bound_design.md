# Prospective E317 full-output source-maximum template-sum bound

UNREGISTERED/UNEXECUTED design after E315's independently verified partial rescue.
E316 exposes large model-relative word ambiguity; a computational bound still
cannot supply missing semantics. Qualify a complete-output bound separately,
preserving actual word/path scores, old engines/source/caps and native closures.

Enumerate every labelled writing-action chain matching the observed output:
literal fixes one source codepoint; background consumes1..B arbitrary source
codepoints; a rule fixes its source spelling. Each chain defines sourceword
length, fixed/wildcard source positions, action starting offsets and product of
positive action weights. No originalwordlength or dictionary oracle. Multiunit
output segmentation and same-emission collisions remain distinct labelled paths.

Merge known sourceprefix with a chain's fixed slots; incompatible/too-short
chains contributezero. For each action start, denominator lowerbound includes
base1+M*min(B,remaining)*epsilon and ALL rules guaranteed by the merged fixed
positions, including nonmatching/unchosen rules and the chosen rule itself.
Unresolved possible rules are omitted only from this lowerbound, never actualq.
Maximize proper-EOS sourceword probability under the merged source constraints,
using exact constrained continuation kernels/qualified row-plus-second-symbol
sharing. Multiply that maximum by chainweight/denominatorlowerproduct.

Any eligible word's total jointmass <=SUM over chains of these maxima, even
though different chains can maximize on different words. This is a deliberate
UPPER bound, not a decoded word, maximum individual path or total evidence.
Intersect with the already qualified first-writing-action/source bound. Strict
pruning/ties/full tree cover remain unchanged. A partial sum may stop only once
it reaches the other valid bound, because the final minimum is then known; a
partial sum below that bound must NEVER be used for pruning.

Qualify every template/path coverage, constrained source maxima, denominator
lowerbound and all sourceword-prefix inequalities against exhaustive E295
controls before historical adoption. Save complete templates/labels/proofrows/
exact scores/certificates and explicit template-resource errors. No source
mutation/normalization/alphabet change or calibrated posterior/native inference.
After independent qualification register an identical-budget E315 comparison.

## Plain-language explanation

**Question.** Can considering the entire observed output safely reduce the search
more than checking only its beginning?

**Approach.** List every possible sequence of writing actions, find a generous
sourceword score for each sequence, add those upper scores and verify the bound
against exhaustive small examples.

**Findings.** None yet; this proposal needs frozen code and independent checks.

**Limitations.** Different upper scores may come from different words, so their
sum is a search bound and must not be treated as a probability or reading.

**Next step.** Register qualification, then measure matched historical resources
only if its complete-output bound passes the independent audit.
