# E045 — Competing-tail handwriting pilot

Completed 2026-09-22. Source-guided, unblinded visual review; no corpus correction or decipherment.

## Plain-language explanation

We checked the handwriting behind three possible relationships: r/m, l/m and the longer ending iin/m. A fixed rule selected the examples before we viewed new pictures. It also selected qokam alongside qokar, qokal and qokaiin from the same physical folio, and an example where m occurs inside a line rather than at its end.

Eleven of twelve selected words could be located. The remaining page had no approved mapping and was not replaced. The mapped examples look consistent with their transcriptions and positions. The interior otam is visibly followed by another word, while its otaiin counterpart can end a line. None of the selected m examples looks like an obvious separate raised insertion, although this small, informed review cannot establish how common such writing is.

The pictures keep several explanations possible. Similar-looking prefixes and different endings do not show that words have the same sound or meaning. Next we should compare candidate rules with a probability model that accounts for word length, because the older character-prediction scores were given the correct length in advance. A rule changing iin to m changes length and needs that fairer comparison.

## Selection and scope

The frozen algorithm selected12 slots from1,285 included relation-event rows among2,679 candidates. Each selected complete ZL/IT locus agrees, but this does not make the two witnesses independent. Canonical boundary compatibility, training membership, same physical folio and fixed position requirements were enforced. Stable hashes choose groups and events; image availability and prediction gains play no role. There are12 unique occurrences and loci across6 selected pages. The ambiguity and reverse pairs are intentionally diagnostic, not a random manuscript sample.

The fixed sample has three ordinary interior-A/last-m pairs, one ambiguous m with three actual counterparts, and one interior-m/last-A pair. All failed and excluded frame records remain saved. Selection was independently reconstructed before visual interpretation.

## Every selected slot

| Slot | Locus / token | Position | Outcome |
|---|---|---|---|
| P_RM_A | f86v6.9 / dar | interior | Unmapped; no replacement |
| P_RM_M | f86v5.36 / dam | last | Provisionally localized |
| P_LM_A | f88r.30 / cheol | interior | Provisionally localized |
| P_LM_M | f88r.31 / cheom | last | Provisionally localized |
| P_IIN_M_A | f80r.27 / olkaiin | interior | Provisionally localized |
| P_IIN_M_M | f80r.18 / olkam | last | Provisionally localized |
| A_M | f77v.40 / qokam | last | Provisionally localized |
| A_1 | f77r.16 / qokaiin | interior | Provisionally localized |
| A_2 | f77v.13 / qokal | interior | Provisionally localized |
| A_3 | f77r.19 / qokar | interior | Provisionally localized |
| R_M | f86v5.34 / otam | interior | Provisionally localized |
| R_A | f86v5.24 / otaiin | last | Provisionally localized |

The l/m pair cheol/cheom lies on consecutive lines of f88r. Both can be localized with their neighboring words; the different final shapes are visible, but they are not assigned a shared identity. olkaiin/olkam on f80r provides the longer-tail comparison. Its terminal m-like mark is compact, whereas the iin transcription corresponds to several short strokes. This difference alone does not establish abbreviation.

The ambiguous qokam on f77v and qokar/qokal/qokaiin on f77r/f77v share a frozen physical-folio group. All four selected words and immediate neighbors are visible. The manuscript could contain different words with similar prefixes; the picture does not resolve that possibility. The fixed f77v mask clips some far-right line text, including the full end of the qokal line, but the selected qokal and its neighbors remain inside it. Final qokam is visible close to the frozen right edge; no envelope was widened.

The reverse comparison on f86v5 is especially useful for rejecting an absolute placement rule: otam is followed by aiin on the same line, and the selected last otaiin follows olkar. This repeats the already known existence of exceptions; it is not a new universal distributional claim. The separate final dam is also localized, while its selected dar counterpart on f86v6 remains unmapped.

## Interpretation and limitations

Observation: mapped candidates correspond provisionally to their original line contexts; terminal forms occupy ordinary text positions, including an interior m and line-final multi-stroke tail. No clear separate elevated insertion is apparent among these selected m words. Sloping baselines, taller terminal strokes and the informed reviewer prevent precise elevation claims. No population frequency or absence of raised writing is inferred.

Inference: an explanation that requires every m to be a separate raised addition or every long tail to disappear at line end does not describe these examples. This does not test more flexible allography, contraction, lexical difference or copying accounts. H009 single-sign allography and H003 multi-sign contraction remain unestablished and distinct. H010 botanical and H011 Hebrew claims receive no evidence.

This is not blinded or independent paleography. Full-locus agreement excludes difficult witness disagreements, and the few selected cases cannot establish sound values, word identity, ligature segmentation or scribal timing. The operational coverage gate passes through two ordinary pairs and the ambiguous anchor with three partners; passing is only coverage. No transcription was edited or statistical predictor refitted.

## Verification, preservation and exposure

Five original scans total13,623,330 bytes; four were downloaded and one pinned E034 original reused. Twenty-two exact PNG crops contain5,051,168 verified source pixels. Their displayed JPEG85 aids retain dimensions but are lossy; the archived PNG arrays, not display bytes, are the exact-pixel artifacts. Five masked JPEG65 overviews were navigation aids. All derivations, hashes, source dimensions, bounds and timestamps independently replayed. Seven selection tests pass; all1267 prior unique hashes remain intact. Hash checks do not validate visual judgments.

No new f86v6 image was acquired. Exact ordinary-page masks are conservative heuristics, not verified physical leaf boundaries; incidental border fragments cannot be guaranteed absent. The f86v5 composite also shows the documented training f86v3 surface. No neighboring text was transcribed or used statistically. Main holdout text was not computed or reassigned. Yale attribution/rights assessment remains unchanged; no external publication of scans. No GPU/Azure or ongoing process.

A temporary Git object-file creation error while committing E044 succeeded on scoped retry; no prior artifact changed. E045 analysis and image verification had no scientific failure. All crop attempts are retained.

## Next decision

Close this bounded visual pilot. Further pictures selected by the same reviewer are unlikely to establish identity. A separate probability experiment can address a concrete limitation of the older length-conditioned models: compare r/m, l/m and iin/m while including the probability of ending a word. Use identical baseline capacity, original strings, fixed development folios and a normalized redistribution of probability within each literal pair. Do not infer a historical mechanism or translation from whichever family predicts best. Freeze mathematical definitions, smoothing, controls, predictions and stop bounds before running.

Artifacts: [protocol](../experiments/E045_competing_image_protocol_v1.md), selection, visual review, exposure, [validation](../results/E045/v1/validation.json), [next design](../experiments/E046_design_brief.md).
