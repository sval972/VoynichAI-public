# E1558 — repeat capacity extends as a cohort finding, not joint robustness

## Plain-language explanation

**Question.** Does the recent constraint on six fixed spelling models also hold on lines where a transcription records uncertain spaces?
**Approach.** Keep the same 525 paired lines and original models. Measure both recorded readings: split at uncertain gaps, or join across them. Neither reading is chosen for its score. Give the first retained word and each current q flag; predict the remaining spelling and length. Compare literal repeats with the largest probability allowed by the same six profiles, even allowing history-dependent profile selection.
**Finding.** Both readings have more repeats than this bound on average. The split reading clears the preset robustness margin; the joined reading does not. The joint robust-extension criterion therefore fails.
**Why it matters.** Strict-line robustness cannot simply be carried over to uncertain-gap lines. A positive point estimate in both readings is useful but weaker than a robust joint constraint.
**Limitations.** Both readings share one transcription and reused TRAIN evidence. The models were fitted on strict lines; distribution differences and gap treatment are not isolated causes. Neither physical spacing, language, copying procedure nor meaning is established. Failure of this sufficient criterion does not accept the models. No certified intermediate breakthrough.
**Next step.** Preserve the bounded nonextension. Do not select the split reading, tune models or change thresholds to rescue it. Assess the next scientific uncertainty against the completed record before another test.

## Frozen evidence

Outcome **BOTH_POLICY_COHORT_REPEAT_OBSTRUCTION**, **AUDIT_PASS**. Freeze `ea49648c6bb73f093c60a49f8f29250460858497`. Equal physical-group event gap per 1,000 original later-tail targets; 2,000 paired group resamples, fixed fits, seed1558000. Central ranges describe sensitivity, not p-values or guaranteed stochastic rejection.

| Reading | Lines/groups | Retained words / later targets | Observed events | Upper expected events | Equal-group gap [central95 range] | Negative groups |
| --- | --- | --- | ---: | ---: | --- | ---: |
| Split | 525/41 | 4,743 / 4,218 | 192 | 130.571834 | 17.226342 [5.834854,29.618356] | 15 |
| Join | 525/41 | 3,963 / 3,438 | 113 | 78.928787 | 12.141922 [.923390,25.491866] | 18 |

Both means exceed2; join lower .923390 does not exceed2. All lines and 686 original exclusion identities/reasons remain. Both full glyph streams match locus by locus; 96 omitted first-word digests differ between policies. The first actual word is dropped separately, so this is not a fixed-word causal intervention. Different denominators and models' off-panel training limit interpretation of raw counts. No matched-policy magnitude test was registered or selected.

## Prior evidence and verification

E003/E008's spacing sensitivity, E1152 context-score robustness and E1168/E1254's position/boundary tests remain separate. E1351's full-policy length/role concentration was unresolved; E1352's unchanged-span concentration was positive. This study tests a different full-word predictive family on their same fixed panel; no historical/global novelty claim. E1549/1550 and E1551's strict/coherent-world results remain unchanged. It does not reopen E1553's mixed-refit enclosure or any old cache/grid scope.

Existing probability/projection instruments were reused; only orchestration was newly qualified. Source-free checks passed in .779s, covering policy-specific omission, never using actual first word as donor, direct/incremental seen mass, target/group denominators, paired bootstrap/JSON, conjunction thresholds, protected-role and query-fold refusal. Two pre-data software errors were preserved with original code and fixed under the prospective ordinary owned-fix policy: alphabet set/tuple comparison and fixture import. A default Windows codec interrupted the registration script's later state/log append; explicit UTF8 fixed that bookkeeping before native execution. Registration was already written, no source payload was consumed by that interruption.

Native producer 9.665704s/173.95MiB; auditor 11.620243s/172.37MiB. Maximum audit difference 5.414e-12, below frozen1e-8; counts, identities, paired draw indices and outcomes exact. Both phases used the SAME freeze. No native failures, retries, threshold/cap/precision rescue or censored rows.

Eight NEW derived TRAIN passes consumed and CLOSED: strict ZL frame, paired uncertain frame, phase-specific E1533 ZL fit projection, SAME canonical E1491 ZL producer certificate once per phase. Original raw E030 scopes remain CLOSED. No IT native frame, E1491 auditor payload, raw transcription, protected text, image or external access. Current sources are repeatedly exposed adaptive TRAIN, never pristine confirmation. Checksums/source journals/complete numeric rows and exclusions are retained in results/E1558 and closure metadata.
