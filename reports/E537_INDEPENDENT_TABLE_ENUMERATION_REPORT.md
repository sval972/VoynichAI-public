_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E537 — A second complete method confirms the larger dictionary's 16 keys

Independent unit-domain table propagation completely enumerates the same keys in all 14 frozen E536 cases. The full union has exactly 16 keys; the earlier original/10/25/50-percent word additions have two each, and omitted-word/external-only conditions have zero. Both label presentations agree. This resolves the independent enumeration gap noted in E536, while preserving its original report, code and 180-second timeout unchanged.

## Independent method and why its pruning is safe

Each word constraint has a table of literal dictionary sequences consistent with that query's length and repeated-unit identities. Repeated positions must map consistently, and different observed units must map to different target units. Each observed unit has a domain of possible target labels. Rows incompatible with domains are removed; a unit must retain support in every word containing it. A singleton assignment removes that target from every other unit, and duplicate singleton targets are inconsistent. Repeat to a fixed point, then branch over every value of the smallest remaining nonsingleton domain. Complete leaves must satisfy exact membership and injectivity.

These necessary support removals cannot delete a valid solution; exhaustive branching covers all remaining assignments if no cap fires. The implementation does not import the earlier relational join, word-first backtracker, pattern helper or closed-set graph refinement. It does not require every target value to be used, so it supports dictionary supersets directly. It does not implement full Hall matching propagation; that affects efficiency, not completeness. Fixed time/node/table/solution caps conservatively yield CENSORED, even if a partial list contains zero or one key. Empty observed input has one empty key.

## Correctness and execution

Fourteen scientific fixtures pass, including inconsistent repeats, shared constraints, unused target values, duplicates, literal Unicode lengths and cap behavior. All 15,332 frozen finite query/dictionary cases match independent direct enumeration of observed-unit injections, including the unequal-size cases E535 appropriately refused for its narrower domain. These overlapping finite families test program correctness, not statistical generalization.


The actual known key and E500 countermodel remain in every oracle-retaining positive case. Known-unit and dictionary assumptions do the substantive work. They are supplied by a constructed modern reference, not inferred physical glyphs or an established manuscript language. More compatible keys under added words demonstrate dictionary-dependent ambiguity; they do not provide translation confidence or semantic correctness. No new native/protected text/images, language model fitting, source acquisition, GPU/Azure, publication or researcher contact occurred. Storage guards close cleanly; the separately notified source transfer continues independently.

## Next step

Carry these exact results into the internal methods paper with a clear distinction between known-generator recovery, incomplete vocabulary failure, contextual ranking failure and native decipherment. Prioritize independently grounded physical writing units and semantic relationships for manuscript progress, rather than enlarging an already excluded finite native model until it fits.

## Plain-language explanation

**Question.** Can another program finish checking whether the larger word list permits exactly the reported answers?

**Approach.** The new program removes unit choices that no complete word can support, then tries every unresolved choice. We checked it against small cases whose every possible answer can be listed directly.

**Findings.** It independently confirms all saved results, including exactly 16 answers for the largest list. The earlier program's timeout is still recorded.

**Limitations.** This solves a known test problem under supplied rules and dictionaries. It does not tell us Voynich's real units, language or meanings.

**Next step.** Explain this method evidence in the paper and use manuscript images to test the physical assumptions that remain unknown.
