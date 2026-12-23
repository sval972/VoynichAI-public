_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Supplied encoding rules constrain readings; word fit does not establish meaning

Internal methods addendum v0.10, 14 October2026. Unsubmitted and unpublished. Retrospective extension of [v0.9](../v0.9/manuscript.md); all1001inherited claim definitions and prior editions remain unchanged. [Exact claim ledger](claim_table.md). No manuscript language, key, sounds, meanings or decipherment established.

## Abstract

An attractive dictionary reading is not enough to identify an intended text. On an already exposed constructed reference, a frozen character prior detects word-order structure yet fails hard key selection. A supplied generator rule excludes earlier wrong keys and enables complete recovery of a small compatible set, while retaining a known wrong countermodel. Structural refinement explains most correspondences when the exact word set is supplied. A larger dictionary admits additional alternatives even with the correct original words retained. Independent finite qualifications and distinct complete constraint algorithms separate computational correctness from representational and semantic assumptions. Positive results concern a known modern reference and weaker frozen corpus controls; none provides a Voynich reading. The remaining research need is independently grounded writing units and semantic relationships.

## Questions that must remain separate

Software can calculate exactly and still answer a question based on the wrong writing model. A candidate can fit every allowed word while disagreeing with the intended text. A language model can prefer one string without establishing that it is grammatical, historically appropriate, intended, or a translation. We distinguish arithmetic correctness, completeness of a finite search, identification within that supplied family, prediction on previously unopened material, and interpretation of an unknown manuscript.

This addendum joins known-source controls, a frozen external evaluation and independent algorithm audits. The known source is the complete registered REFERENCE_TRAIN section of a modern related translation, not the full original document, a medieval sample, or native confirmation. Its word view retains documented punctuation and uncertainty differences; E513/E519/E520 preserve those facts without repair. Exposed training results inform subsequent engineering; label presentations and related corpora are not independent manuscript observations. Protected source roles remain governed by their existing exposure records.

## Context information is useful but does not certify a key

The small external prior is trained on 22955 (C1002) literal codepoints. In the hard known-key stress test, the actual key is supplied for audit among 82 (C1003) candidate identities, including wrong dictionary-compatible keys. With context five, its total-score rank is 7 (C1004) and mean-score rank 81 (C1005). The preregistered strict selection prediction fails. A length-only baseline uniquely selects the actual reading in this candidate set, so successes under shorter contexts cannot establish an added contextual advantage. Different total and length-normalized rankings are retained rather than choosing whichever score looks better afterward.

All 11 (C1006) fixed word-order controls lose to original order under context, with unigram invariance as expected. Thus the model responds to structure, but that capability does not imply reliable discrimination among very similar legal word readings. The E523 decomposition also attributes part of a wrong candidate's advantage to unchanged neighboring words, because their conditioning histories changed. No candidate ranking is a calibrated posterior over keys; alphabet coverage, unknown-symbol treatment, length, source parity and family assumptions matter. Removing the known answer still makes raw ranking choose a wrong answer, without calibrated abstention.

A separate frozen evaluation obtains 8 (C1007) previously unopened external validation sources after fixing source choice, parser, representation, model and scoring. It admits 570 (C1008) fixed-prefix contexts and retains 43 (C1009) refusals. All 111150 (C1010) segment scores are independently checked. The original wins the fixed equal-length two-letter swap comparisons in every usable source at the contextual orders, though one margin is tiny. These swaps need not be dictionary-compatible and are a weaker task than the hard key problem. Context can predict local forms on a restricted fresh task while still failing fine decoding selection. The untouched validation/final remainder stays closed, and the model is not tuned to these outcomes.

## The effect of supplying a generator rule

The broader expansion model permits an observed unit to emit a nonempty Unicode string. That can form dictionary words while shifting the boundary between letters and marks. In the constructed reference, the generator actually uses BASE_MARK: a base followed by its Unicode marks is a unit. Adding that known rule excludes all 80 (C1011) earlier wrong keys. Both the actual key and an alphabet-preserving wrong swap survive. The adapter qualifies against 1024 (C1012) finite cases before full inference.

Under the narrower supplied family, the complete exact-dictionary solution set has 2 (C1013) keys. They agree correctly on 715 (C1014) known word positions and vary at 3 (C1015). All 4 (C1016) independently relabeled presentations return the same decoded set; 3072 (C1017) finite relabel cases also agree. Cipher and dictionary surrogate labels are permuted independently, removing a convenient correlation in the source constructor's sorted numeric unit IDs. The solver receives no true key, intended word order, or countermodel. Those are audit-only values, not search features.

The full control has 219 (C1018) observed unit types, 718 (C1019) original word occurrences and 473 (C1020) supplied dictionary types. Its remaining alternatives exchange the known literal units `ड` and `डं`, changing forms `दण्ड`/`दण्डं`. This documents literal ambiguity, not an independent grammatical or semantic judgment. Correctly leaving alternatives is preferable to presenting first-returned order as a reading. Complete-set unanimity is conditionally correct here because the audit-known intended key belongs to the enumerated family. Truncated agreement in the broader earlier experiment included wrong words and remains a warning.

The supplied partition is a representation assumption, not a repair to the old experiments or evidence that Voynich has these components. Abbreviation, allography, state-dependent rules, noninjective writing and other mechanisms can lie outside it. A high fraction of recovered words in this control is not a fraction of Voynich deciphered.

## A structural explanation with a strict closed-set boundary

After parsing into supplied units, a key is an injection between opaque unit alphabets. Such a map induces an injection of unit sequences. If distinct query-word and dictionary-word sets have equal finite size and every mapped query is in the dictionary, the induced word map is onto the dictionary. This closed-set equality permits a structural incidence comparison that is not valid for an arbitrary dictionary superset.

Start word classes by length and unit classes uniformly. Refine each word using its old class and ordered unit classes; refine units using their old class and the multiset of word-class/position incidences. Shared class palettes and inclusion of old colors make each step isomorphism-invariant and monotone. Any valid bijection preserves every class inductively. Unequal class histograms therefore exclude a bijection under this domain. Equal colors remain only necessary; exact within-class permutation and whole-word-set checking establish sufficiency if all cases complete.

The exact control forces 217 (C1021) singleton unit matches and leaves one pair interchangeable. The finite implementation checks 15332 (C1022) declared cases; unequal word-count problems are explicitly refused rather than falsely rejected. The refinement is a useful certificate for this particular closed problem, not a new general graph-theory novelty claim, a solution for unknown segmentation, or a method for applying exact word-frequency counts to a normal language dictionary. Large symmetric classes may still require factorial search, and caps retain CENSORED status.

## Dictionary coverage changes the answer set

The fully admitted already exposed external TRAIN contexts contain 1888 (C1023) distinct literal word types, of which 1864 (C1024) are additional to the original dictionary. They omit 449 (C1025) original types. This limited heterogeneous sample is not a complete historical dictionary; shared literal forms and short-window absence do not establish independent provenance. The robustness controls retain every original word deliberately, so oracle vocabulary coverage remains explicit.

Fixed hash-prefix additions of 187 (C1026), 466 (C1027) and 932 (C1028) words leave the original two-key set. Adding every available extra yields a dictionary of 2337 (C1029) words and 431 (C1030) target units, with 16 (C1031) compatible keys. All include the known intended/countermodel witnesses in the positive conditions. Complete-set agreement covers 712 (C1032) positions, leaving 6 (C1033) varying positions. Unseen target units need not be assigned: this is an observed-unit injection into a larger inventory, not a surjection over every dictionary symbol.


Figure. Fixed added-word prefixes and complete compatible-key counts, with the correct BASE_MARK rule and every original word supplied. Points are discrete measurements on one constructed control; hash presentations are dependent, and no interpolation law or manuscript success rate is asserted. Exact figure data are saved beside the image.

Removing the first actual word from the full union gives zero keys, as does the external-only list. These complete negatives exclude their exact wordlist/family combinations. They do not reject Sanskrit, decide another language, or provide a general missing-answer confidence rule. Membership has no fit when coverage fails in this family; other models or word lists remain different questions.

## Independent enumeration without rewriting a timeout

The relational producer reports complete sets, and a separate checker validates every returned candidate. The older word-first backtracker times out on the full union within its unchanged registered limit; its result and original report remain intact. A subsequent independent table-support algorithm qualifies 14 (C1034) fixtures and 15332 (C1035) complete finite cases, then completely matches all 14 (C1036) frozen full-source conditions. Its finite audit directly checks 27062 (C1037) observed-unit injections. This later evidence resolves the enumeration gap; it does not retroactively turn the original timed-out experiment into a completed run.

The table method retains only dictionary rows supported by current unit domains, intersects each unit's support across all containing words, and removes singleton-assigned values elsewhere. These are necessary conditions for a valid injective key. Stable domains are searched exhaustively by unit choices, with exact leaf membership checks. It imports neither the old relational join nor backtracking/refinement code. Node, time, row and solution caps conservatively report CENSORED, never unique or zero from truncation. Independent complete agreement is stronger evidence of computational correctness; it still cannot establish the family as a physical manuscript model.

## What remains missing for the manuscript

The fixed native finite constant-string branch remains excluded under its original limited routes, directions, words and vocabularies. Enlarging it until an attractive match appears would not address why its units or meanings should be right. The current physical branch has 77 (C1038) exact-role TRAIN image metadata candidates and 640 (C1039) bounded annotation geometries from a third-party source. Those are discovery annotations, not independent primitive glyph or scribe truth. Source software suggests a coordinate transform, but exact raster identity, orientation, frame and mark roles still require checking. No new native image view occurs in this editorial build.

The user's Indic upper-joining clue remains a testable composition question. Raw longest-dark-run measurements were confounded by borders and a mask that can delete ink; numerical correctness does not establish the role of a stroke. Plant, calendar and activity clues likewise need independently constrained depicted objects and exclusive inscription ownership before words become cribs. Narrow peripheral fixed-value failures do not close central captions or picture-based strategies generally. Hebrew/Juniper/final-form clues remain unconfirmed. These physical and semantic branches can add evidence unavailable to dictionary compatibility alone.

## Reproducibility and readiness

Every new displayed quantitative result is bound to a saved JSON value, path, operation, type and hash before compiling prose and figure. All inherited definitions and original editions remain unchanged. Selected inputs are freshly checked; no fresh full historical byte audit is claimed. Native/known-source protections and external exposure records remain intact. Independent software audits are internal verification, not external replication, peer review or proof of novelty. No new corpus evaluation, source pixel view, model training, publication or researcher contact in this editorial build. Human authorship/responsibility, novelty, source redistribution and external review remain unresolved before any submission.

## Plain-language explanation

**Question.** What has the recent research taught us about getting a convincing reading?

**Approach.** We tested different kinds of help separately: a language score, the known rule used to construct a test cipher, and word lists of different sizes. We used programs that solve the constraints differently and checked them against small examples whose complete answers can be listed.

**Findings.** A program can recognize useful language patterns yet choose a wrong key. Supplying the correct grouping rule makes the known control much more solvable, but some answers remain interchangeable. Adding more words gives more possible answers. Complete searches make those alternatives visible instead of hiding them behind a preferred guess.

**Limitations.** We know the construction of the reference test. We do not know Voynich's true writing units, encoding mechanism, language or vocabulary. These results strengthen our tools and show where assumptions can mislead; they are not translations or a percentage of decipherment.

**Next step.** Check actual writing geometry and illustration/text relationships, with independent controls, so future decoding models rest on evidence beyond dictionary fit. Preserve uncertainty and require predictions beyond examples used to build the model.

Internal, unsubmitted and unpublished. [Latest independent enumeration report](../../../reports/E537_INDEPENDENT_TABLE_ENUMERATION_REPORT.md), [hard contextual failure](../../../reports/E522_EXTERNAL_PRIOR_KNOWN_STRESS_REPORT.md), [frozen weaker validation](../../../reports/E525_FROZEN_EXTERNAL_VALIDATION_REPORT.md).
