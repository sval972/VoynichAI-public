# E075 - Final-form set identifiability in known controls

2026-09-24. [Protocol](../experiments/E075_final_set_protocol_v1.md). A controlled test of the user's final-letter clue. All calculations use existing modern known-language controls; no Voynich mapping or language identification is attempted.

## Plain-language explanation

Hebrew has five special letter forms used at word endings. If a word's letters are shuffled, the ending position disappears, but the word should still contain at most one of these special forms. We tested that rule directly in our Hebrew source, then hid the alphabet labels and searched for every five-symbol set obeying it.

Four sets fit the learning passage. Only the actual Hebrew final-letter set also fits both evaluation passages. The same search found many misleading sets in Arabic initially, but none survived both evaluation passages. This shows why one passage and a suggestive pattern are not enough.

The clue also exposes errors in our decoder: all eight earlier Hebrew keys violate this rule. Even the much improved key violates it in two learning words. A constrained search could avoid such keys. We will test that prospectively; knowing a final-letter group still does not tell us every letter or recover a translation.

## Assumptions and source audit

The registered Hebrew forms are U+05DA, U+05DD, U+05DF, U+05E3 and U+05E5: ך, ם, ן, ף, ץ. This is known information about the chosen HE_FINAL control, not an inferred inventory for Voynich. The five-member count is fixed before enumeration; no alternate cardinality was tried.

| Stage | Words | Words containing a final form | More than one final form | Nonterminal final form |
|---|---:|---:|---:|---:|
|Estimation|3000|569|0|0|
|Evaluation 1|2000|573|0|0|
|Evaluation 2|2000|656|0|0|

All 1,798 final-form occurrences satisfy both tested conditions in these 7,000 normalized words. This supports the constraint for these controls; it does not establish exception-free historical orthography. Source normalization, editor boundaries and the chosen modern character inventory remain material assumptions. Position audit.

## Enumeration without plaintext labels

The enumerator receives encrypted word bags and alphabet size only. Every candidate contains exactly five observed symbols. A symbol repeated within any word is ineligible; symbols co-occurring in a word conflict. Feasible candidates are five-member subsets without conflicts. Candidate sets were frozen and hashed before their evaluation-stage counts were computed. These evaluation intervals were already exposed in earlier studies; the ordering is provenance discipline, not fresh confirmation.

| View | Eligible symbols | Estimation-feasible sets | Survive evaluation 1 | Survive evaluation 2 | Survive both |
|---|---:|---:|---:|---:|---:|
|Arabic|20|194|5|8|0|
|English|7|0|0|0|0|
|Hebrew|12|4|1|1|1|
|Latin|3|0|0|0|0|

The surviving Hebrew set equals the actual hidden final-form set. It was not unique on estimation alone. Arabic's 194 initial matches demonstrate structural false positives under the same question. These four sources cannot establish specificity across all languages, scripts, historical hands or cipher families. Candidate sets; all stage assessments.

## Existing key diagnostics

| Key | Estimation violations | Evaluation 1 violations | Evaluation 2 violations |
|---|---:|---:|---:|
|Known true Hebrew key|0|0|0|
|E071 selected key|193|163|170|
|E072 selected key|2|4|8|

All eight searched Hebrew keys have at least one estimation violation and imply the wrong final-letter set. The E072 key is close but still fails a necessary condition verified in the control source. This adds a distinct constraint beyond dictionary membership. It would not, by itself, distinguish swaps among the remaining regular letters or determine the identities of the five final forms within their group. All key subsets.

## Interpretation and next experiment

This is a useful controlled consequence of the user's clue. It supports testing a constrained decoder when the source language and final-form inventory are known. Applying it to Voynich would additionally require defensible symbol units, word boundaries, preserved counts and a justified inventory assumption. No such native conclusion follows here.

[E076 design](../experiments/E076_design_brief.md) proposes type-weighted search on all four controls, with an additional Hebrew branch for each of the four estimation-feasible final sets. It must retain all four branches rather than choose the known true set from evaluation results. Selection will use estimation score only, followed by a newly reserved interval. The larger constrained candidate budget must be disclosed; no speed advantage or cross-language identification claim is planned.

## Verification

Eight scientific tests pass. Independent exhaustive enumeration checks 16,317 eligible combinations, reproduces all 198 feasible sets and 594 stage assessments, and performs 1,449,000 literal-word checks. Nine Hebrew key subsets and all 7,000 source words are independently audited. All 2,988 prior hashes remain intact. No GPU, Azure, native text or background process remains. [Validation](../results/E075/v1/validation.json).
