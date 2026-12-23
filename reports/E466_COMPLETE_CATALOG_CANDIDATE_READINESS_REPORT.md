# E466 — Complete metadata ledger retained but fixed candidate policy is not ready

Corrected arithmetic/source-row audit passes; P2NOT_READY. All314source rows retained, zero period/place candidates under the exact fixed policy and one geographic row with an unparsed date. No manuscript is selected. This is a result of the explicit first-comma place/date extraction policy and strict date grammar, not evidence that relevant Indic manuscripts do not exist or that H012is false.

The original implementation stopped before ledger/date outputs because it required unique displayed item-id text. A post-failure schema diagnostic found24rows labelledLJS180and no missing IDs. Original entrypoints/preregistration/fixture output/guard/log preserved and incompleteoutputs bound. A separately frozen v2 removes only duplicate-label rejection, keeping missing-ID refusal and every source ordinal, field, date/place criterion, gate andfirst3selection unchanged. Duplicate labels are not merged or counted as independent manuscripts. No ambiguity/era conversion or period widening to obtain a preferred source.

Nine fixtures (six original plus three duplicate/missing/unique-row checks) pass. Independent regex row/field extraction, separate date predicates and exact link/source-order comparisons reproduce all314rows, every exclusion and the empty shortlist. Same source snapshot, entity decoding and unchanged source estimate qualifiers explicit; catalog dates are not independent chronology. Correctedproducer/auditguards3.04/3.06seconds clean; originalreturn1is a source-row assumption failure, notphysicaldiskfault. No native/protected/class/transcription/pixel values, network/GPU/Azure/contact/publication/reset.

Inference: individual structured catalog metadata is preferable to assuming every human-readable origin string has uniform comma-separated place/date fields. The strict grammar also leaves foreign-era or complex dates unresolved. Do not silently expand this completed parser/policy or label language as script. A further source-directed lookup must separately freeze selection from geographic leads and use actual structured date/script metadata; preserve thisNOT_READYresult. We have not rejected the proposed Indic visual comparison.

## Plain-language explanation

**Question.** Can the catalog's short origin descriptions directly identify suitable historical comparison samples?

**Approach.** We fixed a conservative date/place rule, kept every row and checked the whole extraction independently.

**Findings.** The fixed rule selects none. A repeated shelfmark first caused the program to stop; a narrow correction keeps those repeated rows separate, and the complete result remains inconclusive for source selection.

**Limitations.** Catalog descriptions have complex formats and repeated identifiers. Failure of this selection rule does not show that suitable manuscripts are absent.

**Next step.** Use properly structured individual catalog metadata for documented geographic leads before choosing images or comparing scripts.

[Original protocol](../experiments/E466_FIXED_CATALOG_PERIOD_CANDIDATES_PROTOCOL.md), [narrow correction](../experiments/E466_DUPLICATE_ITEM_ROWS_CORRECTION_V2.md), [summary](../results/E466/v2/summary.json), audit.
