from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E540_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E540_scoring_input_binding_v1.json')['bindings'],**load('data/metadata/E540_output_binding_v1.json')['bindings']};verify_bindings(bindings);a=load('results/E540/v1/independent_frozen_prior_audit.json');s=load('results/E540/v1/summary.json');assert a['status']=='pass' and s['P1']=='FAIL_ACTUAL_NOT_BEST_BOTH_ORDER5' and all(r['competitors']==7 and r['status']=='FAIL' for r in s['P2'])
for tag in ['E540_COMPLETE_FAMILY_SCORING_INPUT_FREEZE','E540_FROZEN_PRIOR_COMPLETE_FAMILY_COMPARISON','E540_INDEPENDENT_COMPLETE_FAMILY_PRIOR_AUDIT']:check_guard(tag)
report='reports/E540_FROZEN_PRIOR_VALID_UNIT_FAMILY_FAILURE_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E540 — Frozen character prior fails even on equal-length valid-unit alternatives

The unchanged E522character prior does not identify the intended known reference reading among E537's independently complete16known-unit keys. Actual total-score ranks at context0/2/5are6/13/13; mean-score ranks are8/16/15. Both registered predictions fail: order5does not select actual under either score, and it loses against wrong readings with exactly the same eventcount. This is a stronger diagnostic than attributing the earlier E522failure entirely to length differences.

| Context | Actual total rank | Actual mean rank |
|---:|---:|---:|
| 0 | 6 | 8 |
| 2 | 13 | 16 |
| 5 | 13 | 15 |

Exactly8candidate keys have6276scored events, including actual and7wrong keys; the other8have6277. Length therefore ties actual with seven alternatives and cannot choose a key. All candidates have the same2UNKoccurrences. At context5the best wrong total exceeds actual by14.4841337752logunits, and its reading has the same eventcount as actual. The score difference is not a calibrated posterior, error probability, grammar judgment or translation confidence.

## What was frozen and checked

All16keys were independently completely enumerated before this experiment. The correct BASE_MARK unit rule and original vocabulary remain supplied, with the fixed external-word superset. We prepared every literal reading and the same52legacysegments/714scoredwords, preserving fouruncertaintyboundaries. OpaqueSHA256identities prevent actual-key labels from entering scoring inputs. The prior receives only candidateidentities/texts and its unchanged frozen model; the actual key is consulted only after allscores are saved. No refit, smoothing change, source repair, spelling normalization, alternate score choice or new corpus exposure.

The actual reading's scores and eventcounts match frozen E522oracle values, confirming representation/model parity. Nine existing scientific probability fixtures pass. Independent reconstruction of33080modelcountrows, all48aggregate results and2496segment scores agrees, as do allrankings/equal-lengthfacts/keycost/length and missing-answer controls. Removing actual still yields rawwrongwinners and no calibrated abstention. No new native/protected text/images, GPU/Azure, model training or language ranking; all physicalguards close cleanly.

The family is narrower and better matched to this known generator than E522's broader variable-string pool. Thus this result does not revise E522 or constitute a contextual rescue. It shows that known grouping and dictionary-compatible words can leave alternatives the current small prior ranks badly. E525's weaker fresh equal-length letter-swap success remains valid for its distinct task. Modern reference spelling/punctuation/view parity with the heterogeneous external corpus remains unestablished. A literal source mismatch is called wrong here; neither original nor alternate form receives independent semantic or grammatical certification.

## Implication and next step

Structural consistency narrows possible readings but does not establish the intended meaning; the small character prior is insufficient for this fine discrimination. Do not promote a preferred likelihood reading, tune until this exposed case wins, or assume a larger model automatically solves it. First characterize which specific local unit substitutions create the equal-length alternatives and which score footprints drive their preference. That can reveal whether the remaining decisions are locally independent at the model's short context horizon. Independent physical and semantic evidence is still needed for manuscript progress.

## Plain-language explanation

**Question.** Can the same language model choose the correct answer once every candidate obeys the known test cipher's grouping rule?

**Approach.** We scored all16previously verified answers with the unchanged model, then compared with the known source and checked every score independently.

**Findings.** It still prefers wrong answers. Seven wrong options have exactly the same length as the correct one, so choosing shorter text cannot explain away this failure.

**Limitations.** This is a known reference test; the model sees short character patterns, not a guaranteed understanding of grammar or meaning. The corpus and reference also have unresolved representation differences. It does not read Voynich.

**Next step.** Find precisely which small substitutions fool it, while continuing toward independent manuscript-image and picture/text evidence.
''',encoding='utf8')
dump(Path('results/E540/retention_validation.json'),dict(status='pass_arithmetic_both_primary_predictions_failed',candidate_keys=16,actual_total_ranks=[6,13,13],actual_mean_ranks=[8,16,15],equal_length_wrong_keys=7,prior_unchanged=True,original_oracle_parity=True,segment_scores=2496,not_native_or_semantic_certification=True))
print(dict(sealed=seal('E540',report,'E540 unchanged prior fails on complete16known-unit keys:actualtotalranks6/13/13,mean8/16/15;7same-lengthwrongcompetitors,order5failure survives length control. All2496segmentscores audited, no refit or native inference.', [], 'Frozen prior diagnostic on complete supplied-unit alternatives, including genuine equal-length failure',bindings)))
