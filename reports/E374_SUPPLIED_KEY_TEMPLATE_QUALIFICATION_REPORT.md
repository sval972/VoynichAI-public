# E374 — Supplied-key recognition avoids accepted errors but fails coverage

G1/G2/G3/G5/G6 PASS; G4 FAIL. At the primary32grid, threshold100gives19/23accepted-correct,0accepted-wrong,4refused; threshold160gives23/23accepted-correct with no refusals/errors. The frozen gate required at least21correct accepted at each cutoff and no accepted errors. It fails despite favorable160performance. Sensitivity16has the same counts; it does not replace the primary result. This fixed representation/decision policy is not ready for word decoding or handwriting claims.

The supplied printed alphabet's23reference shapes are distinct at32. All92integer replication/translation cases retain exactly the same grid occupancy at both resolutions. All46duplicated-shape alias controls and2blank controls refuse. In92wrong-key transfer controls, accepted shape matches return shifted identities rather than any original-correct identity; labels are supplied, not recovered from the ink. Synthetic alias/blank tests check operational ambiguity handling, not performance on arbitrary unknown writing.

| Grid | Evaluation cutoff | Correct accepted /23 | Wrong accepted | Refused | Forced unique best correct /23 |
|---:|---:|---:|---:|---:|---:|
|32primary|100|19|0|4|21|
|32primary|160|23|0|0|23|
|16sensitivity|100|19|0|4|21|
|16sensitivity|160|23|0|0|23|

The four primary100refusals are a,c,d,x. Forcing the top score would wrongly call a→i and c→a; d/xretain the right best identity but miss the fixed score/margin requirement. All complete score vectors and exact rational values are retained. These are digital variants of the same printed key, so their counts are not independent handwriting samples or calibrated reading confidence. Thresholds, grid sizes and acceptance criteria were fixed before outcomes; no score threshold is relaxed, failed prediction regraded or favorable resolution selected.

The new method compares whole operational shapes against an explicit supplied alphabet. It does not infer letters from a count of ink components, gaps or holes, and does not rescue E357/E359/E365 failures. E358's supplied printed source has one majority-owned component of area>=12percell at the fixed8connectivity cutoffs. Those complete component pixels are normalized with aspect/orientation preserved to a32/16square occupancy grid. This operational extraction drops small components from the template but preserves all original full source records; it is not a general character segmentation rule. Jaccard scores and a fixed unique-best/4/5score/1/10margin rule allow refusal. The numerical rule is an engineering choice, not a probability or paleographic certificate.

Twelve source-bound scientific fixtures pass. An independent grid-cell overlap oracle and separately implemented exact rational scorer match138source representations,232score records/5,382score entries and92invariance cases. It does not import the production shape module, but shares immutable E358component records and supplied labels. The auditor verifies computation, not independent extraction, intrinsic signs, historical key recovery or handwriting transfer. Both guards close cleanly; producer numerical work1.463s/auditor5.749s, no physical storage events. All inputs/code/test sources were bound before execution.

No target historical word/native text/image, new view/download, dictionary, model fitting, language/sounds/meaning, GPU, Azure, publication or contact. Selection of the already examined130reference and100/160digital controls is explicitly outcome-informed. All old source bytes/results remain unchanged. Scoped seal freshly checks new artifacts/frozen inputs and links previous manifests; no fresh global historical byte recheck is claimed.

## Plain-language explanation

**Question.** Can a program recognize known signs from a supplied historical alphabet without being forced to guess?

**Approach.** Compare every sign against every known template, keep competing scores and refuse weak or ambiguous matches. Test different digital versions of the same printed key and deliberately ambiguous or mislabeled controls.

**Findings.** It makes no accepted errors here, but refuses four signs in one digital version and misses our coverage target. Forcing a guess would produce two wrong readings.

**Limitations.** These are related images of a printed alphabet whose meanings were supplied. We have not tested genuine handwriting or recovered a key; the scores are not probabilities.

**Next step.** Diagnose the refused source shapes without adjusting the decision thresholds. Only pursue a new representation if the preserved pixels identify a concrete reason for the failures; do not apply this failed policy to manuscript words.
