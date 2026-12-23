_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E034 — Three foldout mappings resolved; a raised terminal form needs a coverage audit

2026-09-21. Completed bounded, source-guided mapping audit. No transcription correction, independent paleographic reading, allograph identity or language identification.

## Plain-language explanation

We found the actual image locations for all three cases that were missing from the previous review. The transcription maintainer explicitly links each panel to a particular Yale scan, so we could check the mapping without guessing from the word we hoped to see.

The strongest positive prediction example ends in **am**, written a little higher than the preceding group. The original ZL transcription already notes that it is “raised.” That matters because our character model used the letters and line position, but did not use this comment about how the text was written. It gives us a concrete question about writing layout or possible abbreviation. It does not tell us what the signs mean, and raised writing does not automatically mean an abbreviation.

We also located the missing **om** counterpart to the earlier **or** example. Their initial round shapes and different terminal forms are visible, but these two words on different pages cannot prove that the endings are forms of the same letter. The third case is inside its line, as recorded. Its two transcriptions disagree about spacing later in the line, and that disagreement remains unresolved.

All ten original E033 cases now have source-guided candidate localizations across the two reports. That is a completed small review panel, not ten independently certified readings. No corpus spelling or model result was changed. Next, we will count the existing “raised” annotations and check whether annotated lines account for much of the earlier predictive gain.

## Documented mappings, frozen before new target pixels

The [protocol](../experiments/E034_mapping_protocol_v1.md), [registration](../data/metadata/E034_preregistration.json), mapping freeze and crosswalk precede image acquisition. Original E033 case IDs, selection and scores are preserved.

The maintainer’s [quire14 guide](https://voynich.nu/q14/index.html#f85r1) links f85r1 to Yale child1006228; its [f86v5 entry](https://voynich.nu/q14/index.html#f86v5) links to1006230 and places f86v5 before f86v3 from left to right. The [quire19 guide](https://voynich.nu/q19/index.html#f102r1) links f102r1 to1006251 and orders the f101v1 portion, f102r1 and f102r2 left to right. These links agree with the pinned Yale canvas inventory. The pinned IVTFF specification, page12 Figure2, was visually inspected and confirms the special panel numbering. HTML source copies, retrieval metadata and hashes are preserved.

| Case | Selected locus / token | Yale image | Documented location | Result |
|---|---|---|---|---|
| D3 | f85r1.12 / am | 1006228 | Main text-only f85r1 scan | Candidate localized; visibly raised relative to preceding group |
| P2 | f86v5.27 / om | 1006230 | Left panel, before f86v3 | Candidate localized at line end |
| D4 | f102r1.14 / daor | 1006251 | Middle panel, between f101v1 portion and f102r2 | Candidate localized inside line; later spacing unresolved |

The f101v1 name is explicitly mapped to the project’s existing whole-folio f101v identifier for the split check; the split itself is unchanged. All declared main surfaces in the two composite scans are training material. For f85r1, adjacent physical group f84 is validation: the full original was never displayed. A frozen [500,150,2600,3600] pixel envelope excludes gutter/peripheral areas. It is a conservative viewing restriction, not a documented physical page boundary, and clips some line beginnings. No crop widened it. Original file bytes were retained locally, but only permitted envelope pixels entered previews/crops.

## Case observations

### D3 — the strongest positive example includes an existing raised-text annotation

Visible folio85 and paragraph layout support the documentary mapping. The selected row is the second row of the third paragraph; its ending sequences and neighboring rows locate the final am. Its beginning is partly clipped by the protective envelope, so we do not claim independent verification of the complete line start.

The am group is elevated relative to the preceding group and has a small looped terminal head with a curved descending stroke. The full ZL source line already ends `am<!raised>`. The E032 token view retains am but did not model the comment. This is a source annotation encountered during localization, not a new character reading inferred from predictive success. Relative height is unmeasured on a wavy/sloping line; no function is assigned to it. Earlier dlar/dxar disagreement is outside the selected am.


Full permitted context rectangle. This is one purposively selected extreme case, so it cannot establish the frequency or causal contribution of raised writing. A separate coverage and contribution audit is required before attributing the overall E032 result to it.

### P2 — the planned or/om image comparison is now available

The documented left text panel has visible folio86. The selected row is the second row of its final paragraph, between matching source rows26 and28. Its final sequence oeees / aral / om locates the candidate. A round initial mark and looped descending terminal are visible; a small separate ink point follows and is not adjudicated as punctuation.


Compare the preserved E033 P1 or detail. This is a literal-prefix pair across different pages and contexts, not a controlled demonstration of a common sound or identical meaning. Different terminal appearances are compatible with several explanations, including different signs. No source merger follows.

### D4 — source disagreement is about later spacing, not daor

The middle panel agrees with the documented order. The selected fourth token appears on the second row of the lower text paragraph, in doeey / keeol / qokeo / daor / shey / qoteol / okol. Locus numbers also count labels, so blindly counting fourteen prose lines would be wrong.

The terminal of daor is hooked/angular, and shey visibly follows it. The later ZL division chos.s.or versus IT chos.sor concerns other groups. Separated marks are visible there, but physical gaps do not automatically establish linguistic word boundaries; the disagreement remains unresolved.

Original-pixel daor detail · later spacing detail. No transcription correction is justified by this source-guided pilot.

## Verification, exposure and limits

Eight tests passed for aliases, nontraining/unknown/ambiguous surfaces, canvas identity and viewing-envelope containment. Independent reconstruction verified all three documentary crosswalks, original case IDs, declared surface split assignments, freeze order, image hashes/dimensions and all seven exact-pixel crops. It also reproduced all three masked overview files from the original image bytes and recorded recipe. All548 preceding unique artifact hashes passed. These checks validate provenance and reproduction, not the visual readings.

Three original JPEGs total13,760,251 bytes. No request failed; no GPU, Azure or long-running job. A context PNG could not be rendered by the display transport; a separately labeled same-size JPEG viewing copy was used, with the original PNG retained. Poppler rendered the foliation diagram; the text extractor was not on PATH and its attempted invocation produced no text artifact. The verifier emitted a harmless Python string-escape warning while passing; its exact executed source/hash is preserved. None of these operational issues changed selection, source pixels or judgments.

The exposure ledger records the protected D3 envelope and remaining narrow, unidentified edge fragments in the P2 overview. These fragments were not transcribed, aligned or used in statistics. No main-holdout text computation or split reassignment occurred. Do not describe all pixels as historically unexposed. Attribution: *Cipher manuscript (Voynich manuscript), Beinecke MS408, Yale University Library*. Local image caches are not labeled CC0 or externally published; the E033 rights assessment is retained.

The operational mapping detour is closed for these three cases. H009 still has only bounded positional/predictive support, not common-letter identity. The raised annotation opens an alternative explanation worth measuring; it does not favor Hebrew, verify juniper, or establish abbreviation. H010/H011 remain untested.

Next: [E035 annotation-coverage and saved-score audit design](../experiments/E035_design_brief.md). No model retuning, new letter pair or extended image search. Preserve all E033 failures as historical results; E034 adds evidence without rewriting them. E029 remains preserved/deferred.

Evidence: visual records and full raw source lines, [independent validation](../results/E034/v1/validation.json), crop coordinates, source manifest, artifact seal. Image/source caches remain local with versioned hashes. Read-only audit: `python tools/verify_foldout_mapping.py`.
