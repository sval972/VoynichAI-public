from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E289/v2');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass' and v['complete_observation_contribution_checks']==545
guards=[check_guard(t) for t in ['E289_unit_rule_removal_v2','E289_independent_unit_rule_removal_v1']];failed=load('logs/storage_resume_2026_10_03/E289_unit_rule_removal_v1_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason'];report='reports/E289_UNIT_RULE_REMOVAL_PROPOSAL_REPORT.md'
Path(report).write_text(f'''# E289: removing a unit's own rules does not improve spelling proposals

The independent scientific audit PASSes. Two of four registered research predictions PASS; proposal-match gain and new matches from earlier abstentions FAIL. FULL retains52 proposals with37 annotation-set matches. REMOVE_UNIT_RULES yields50 proposals with33 matches: no corrections, four lost matches and no new proposals among96 earlier abstention entries. Close this removal method and its threshold/refit grid. [Protocol](../experiments/E289_unit_rule_removal_proposals_protocol.md); [validation](../results/E289/v2/validation.json).

## Frozen intervention and findings

For each of148 fold/unit entries, remove all rules emitting that unit while retaining other E286 fitted parameters, copied letters, supplied E280 source prior/units, consumption bound eight and wildcard weight1/1000. Infer actual consumed spellings through the remaining background paths. There is no parameter refit. FULL and removal proposals use the same count .1 abstention threshold, exact binary64 largest-count ranking and lexical tie break, with all alternatives preserved. Every proposal file is saved/hashed before reading E267 annotation alternatives.

| Condition | Entries | Proposed | Matches an annotated fitting alternative | Abstained |
|---|---|---|---|---|
| FULL | 148 | 52 | 37 | 96 |
| REMOVE_UNIT_RULES | 148 | 50 | 33 | 98 |

On the same52 earlier proposed entries, FULL matches37 while removal matches33, below the required gain of three. Among96 earlier abstentions both methods propose zero; the required three new matches fails. Keeping at least FULL's proposal count minus five passes (50≥47). All four lost matches and15 persisting mismatches are retained; no units were selected by known correctness. No proposed top-count margin is below1e-8 in either condition.

The extraction covers400 FULL raw/count groups (500 occurrences),129,788 FULL candidates and145 necessary removal groups/228,799 candidate reconstructions. A raw string must contain a unit for its path count to be positive, but substring presence is not an inferred segmentation. FULL rule and background-length count conservation against E286 holds within1e-8. This test probes a specific inference intervention; it does not establish that self-reinforcement is absent or that all proposals are reliable.

## Independent audit and preserved failure

The reference first agrees with exact labelled-path counts on18,258 E288 source-free word/output cases. It then reconstructs writing likelihoods and actual consumed-spelling flows by separate suffix and successful-prefix recurrences. It checks all545 saved observation contributions, {v['spelling_moment_and_aggregate_checks']:,} spelling/aggregate count entries,129,788 saved FULL word probabilities, every aggregated alternative,296 proposal rankings and296 annotation sets, all cohort transitions and research gates. Historical per-word spelling moments are not stored individually; their comparisons are at the complete observation aggregates after source-free qualification. Exact ranks use retained independently checked binary64 totals. {v['prior_unique_hash_checks']:,} prior unique hashes remain intact.

Original v1 stopped after79 FULL groups/29,820 words because the saved E286 fit has no top-level chosen_background field. The frozen v2 amendment reconstructs that expected aggregate from saved per-observation moments multiplied by raw counts, and writes a separate results version. It changes no model, fit, source, candidate, threshold, ranking or tolerance. All79 v1 records are preserved and identical to the v2 prefix; no removal/proposals/annotation assessment occurred in v1. Both failed and successful logs remain closed.

Producer numerical time {s['seconds']:.1f}s, audit {v['seconds']:.1f}s; producer peak working set {s['memory']['peak_working_set_bytes']/2**20:.1f} MiB. Actual-PID guards report no storage events. No new target/native/protected text, fitting, GPU, Azure, downloads, reset, publication or external contact.

## Interpretation and next step

**Observation:** this intervention loses useful matches and repairs none in exposed development. **Inference:** a rule-removal tuning grid has no current justification. Source-prior preferences, sparse training coverage and genuine multi-spelling ambiguity remain possible limitations. This is not cross-fitting: the weights were fit to the full raw sample before removal. Annotation membership is a set-based diagnostic, not an occurrence-level reading.

Next register a tenfold raw training coverage/resource census: select1,000 occurrences per fold under the unchanged E278 hash ranking, retaining the old100 prefix and held-page separation. Keep E280 dictionaries/priors/units/bound fixed; measure complete candidate sets and necessary raw-substring unit coverage before registering a larger fit. Source supervision, previously exposed historical edition and negative native-family results remain explicit. No native representation or language is adopted.

## Plain-language explanation

**Question.** Do guessed abbreviation meanings improve if we temporarily remove each abbreviation's own guessed rule?

**Approach.** For each abbreviation, I kept the other learned rules and asked which letters it might replace through the fallback model. I froze all guesses before comparing them with historical annotations.

**Findings.** It got worse:33 guesses match known alternatives, versus37 when the rules stay in place. It corrected none of the earlier mismatches and found no meanings for the earlier abstentions.

**Limitations.** This tests one way of reducing a guess's influence. It does not prove that every current guess is sound. We still supply the language, dictionary and ordinary letter values, and have no accepted Voynich reading.

**Next step.** Measure whether a larger fitting sample covers more abbreviations and whether its computations are affordable before training it.
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',writer_sha256=sha(__file__),report_sha256=sha(report),plain_language_complete=True,all_workers_closed_before_seal=True,original_failure_preserved=True,guard_seconds=[g['seconds'] for g in guards]))
n=seal('E289',report,'Conditional unit-rule removal independently verified but proposal improvement FAIL: FULL52 proposals/37 annotation matches, removal50/33, zero corrections/four lost matches/no new earlier-abstention proposals. Two of four gates PASS. Missing aggregate-field v1 failure preserved, frozen v2 uses saved per-observation background moments. Close removal grid; next expanded raw training census.',[],'Exposed historical conditional inference intervention, negative proposal results; no cross-fitting or Voynich reading')
print(dict(status='sealed',paths=n))
