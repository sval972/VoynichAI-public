# E513 — Known-control scope and literal source uncertainty clarified

P1/P3/P4 supported; P2strict `[missing]` prediction FAIL. The original alreadydecodedREFERENCE_TRAINsource has four literal `[missing?]` lines. Its unchangedLETTER_RUN_NFC_LOWERview drops delimiters/questionmark and yields `missing` at indices500/521/540/679. Those four repeated strings exactly account for E499's five-unit disconnected component, whose unit values are the ASCIIletters of that string. The graph component is therefore traceable to a source-annotation pattern, not evidence for a separate Sanskrit writing system or decipherment. Original UNKNOWNsemanticrole and failed exactsyntaxcriterion retained; no silentclassifier/gap exclusion or sourcecorrection.

The bracket-plus-questionmark syntax is an observedsource fact. Interpreting it as uncertain editorial missing-content metadata is a grounded hypothesis, not recovery of the absent material or externally certified editinghistory. Futurecontextscoring must explicitlydeclare whether it treats these markers as gaps, reset context under that hypothesis, and preserve the literal raw source. It cannot silentlyscore `missing` asordinarySanskrit or stitchbothsidesofanunknownpassage. No futuremodel/viewadopted here.

Scope: E193 freezes up tofourheaderlines,66%of remainingLFlinecount TRAIN,17% CAL and remainderFINAL. This selectedsource has4header/56TRAIN/14CAL/15FINALlines. The718wordoccurrences are the completeREGISTEREDTRAINwordset, not a completeoriginalUDHRtranslation. Known-control compatibility/nonidentifiability proofs apply to those exactTRAINconstraints; additionalprotectedcontinuationsmightdistinguishkeys andremainclosed. Source/wordcounts, oldkeys, dictionarydomains, tokenization and all prior numericoutcomes unchanged. No oldpaper silentlyreplaced orregraded.

Fourteenoriginalreferencefixtures and independentTRAINUTF8hash/tokenlist/markerposition/role checks pass. OnlypreservedE193alreadydecodedTRAIN/headerrecordused; originalarchive/protectedranges neverread ordecoded. Source-role and marker-context artifacts retainquestionmarks and byte/character offsets. All718knownwords exactly matchE494input; no corpus or nativeanalysis. Physicalstorageclean. No contextmodel, scoring, Unicodeconversion, network, GPU/Azure, contact/publication.

This also clarifies the paper's terminology: "whole known source" means the whole fixed exposedreference section. Our correctnesscriterion is exact reconstruction of its literal registeredview, not independent grammatical or semantic certification. A linguisticprior can prefer another wording without that proving theoriginalkey. See the separately added [paper scope note](../papers/component_cipher_controls/v0.9/source_scope_note.md); frozenv0.9manuscript/claims/figures/audit and all previouseditions remainintact.

## Plain-language explanation

**Question.** Were all tokens in the known-text test ordinary words from the full translation?

**Approach.** We traced the saved tokens back to the already permitted source section and checked the original markers and split records.

**Findings.** Four tokens came from `[missing?]` lines. The test covers the complete training section, while later parts of the translation remain protected.

**Limitations.** The earlier counts and wrong-key demonstrations still apply to that section. They do not prove nonuniqueness for every part of the translation, or tell us what the missing content was.

**Next step.** Keep the source uncertainty explicit in a separately frozen context representation and leave the protected continuations untouched until evaluation.
