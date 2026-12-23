from pathlib import Path
import sys,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E279/v1');v=load(O/'validation_v2.json');s=load(O/'summary.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E279_wildcard_qualification_v2.py') and v['probability_expected_count_checks']==27190 and v['complete_inverse_set_checks']==1365
guards=[check_guard(t) for t in ['E279_wildcard_channel_qualification_v1','E279_independent_wildcard_channel_v2']]
failed=load('logs/storage_resume_2026_10_03/E279_independent_wildcard_channel_v1_guard.json');assert failed['worker_returncode']!=0 and not failed['storage_events'] and failed['stop_reason'] is None
limits=load(O/'symmetry_limits.json');report='reports/E279_WILDCARD_CHANNEL_QUALIFICATION_REPORT.md'
Path(report).write_text(f'''# E279: arbitrary replacement spellings and a finite-lexicon inverse

2026-10-04. Scientific arithmetic and all four registered predictions PASS under independently frozen audit v2. [Protocol](../experiments/E279_wildcard_channel_qualification_protocol.md); [validation](../results/E279/v1/validation_v2.json). No historical or native recovery claim.

## Removing one assumption

The E277 channel supplied specific marker→expansion alternatives. This model instead supplies marker units x/xy and permits each to replace any candidate substring of length1/2. It has four weights, depending on marker/consumption length. Literal identities and the source prior remain known. Every permitted action enters the normalization even when it cannot produce the observed string. It learns length preferences, not spelling-specific expansion values.

A finite-lexicon trie enumerates all candidate originals compatible with an observation without inventing every possible string. The lexicon is closed: a new original outside it is missing, not an open-vocabulary success. Overlapping/composite marker units and literal/marked collisions retain every path. Resource limits raise an explicit incomplete-result exception rather than returning empty support.

## Outcomes and a declared information limit

| Frozen check | Verified result |
|---|---|
| Conditional mass, probability and expected action/opportunity counts |126word/parameter cases;27,190output checks;36,854paths |
| Complete finite-lexicon inverse versus brute-force support |1,365candidate sets agree |
|60latent fitting updates |Penalized objective nondecreasing; improves≥0.001 |
|Whole-marker spelling symmetry |aa/ab/ba/bb have equal likelihood for rawx in all3parameter settings |

Fit uses20observations with exact expected counts totaling1000 under a supplied six-word prior. These are not1000independent sampled observations. It receives no expansion spelling table or generation paths. Natural-log data loss changes from{-s['initial_log_likelihood']:.6f} to{-s['final_log_likelihood']:.6f}; penalized negative objective changes from{-s['initial_penalized_objective']:.6f} to{-s['final_penalized_objective']:.6f}. Final parameter change is{s['final_parameter_change']:.3g}; no global optimum or exact hidden-parameter claim follows.

For rawx, all same-length originals in this example have the same likelihood because spelling does not enter marked choices. Equal source priors within each length preserve their ties. Thus no single canonical posterior can exceed1/2 under the declared prior; the final maximum is{limits[-1]['max_posterior']:.6f}. This is an exact model-specific symmetry, not a general limit on abbreviation systems. Known context, spelling-specific rules or a different source prior can supply information this model lacks. High support alone would not discover a letter value.

## Independent checks and preserved failure

Twenty-four fixtures cover remaining-length availability, path collisions, marker/literal collisions, composite marker units, equal-spelling blindness, literal anchors, empty originals and explicit resource exceptions. Independent full path enumeration checks every stored probability and expected count, all inverse sets,20exact expected data counts,60likelihood/M-step updates,20posteriors and three symmetry settings. It uses no producer statistics kernel; prior seals remain unchanged.

The original audit failed a sparse-map key assertion: the producer retained an exactly zero expected-count mask reached on dead-end paths, while full enumeration omitted that key. [Diagnostic](../logs/E279_mask_audit_diagnostic.json) preserves the failing case. Frozen audit v2 omits only exactly zero stored entries before comparing sparse maps. Positive counts, probabilities, primary code/results and tolerances are unchanged; original audit/code/closed log remain. The diagnostic helper's first direct invocation failed module import; its module invocation succeeded, recorded in the amendment. This is not a physical storage failure.

Producer{s['seconds']:.3f}seconds; successful audit{v['seconds']:.3f}seconds including prior hash checks. All worker logs closed before this external seal; no storage events, GPU, Azure, download or native/historical corpus read during qualification.

## Plain-language explanation

**Question.** Can we test an abbreviation model without telling it exactly which letters each mark replaces?

**Approach.** I allowed a mark to replace any short stretch of letters and checked every possible short outcome independently. A dictionary search keeps all compatible original words.

**Findings.** The calculations and candidate lists agree. But if a mark replaces a whole word, several originals can be indistinguishable. The program preserves those alternatives instead of presenting one as a discovered reading.

**Limitations.** The test still supplies recognizable ordinary letters, known marks and a language prior. Voynich does not give us those inputs. This model learns only replacement lengths, and a closed dictionary misses new words.

**Next step.** Register a bounded historical test after measuring resources, with the remaining supervision and missing-word limits explicit. Compare support, correct expansions and full observed-string prediction; preserve failures.
''',encoding='utf-8')
(O/'audit_status.md').write_text('Audit v2 PASS. Original v1 sparse-map assertion failed on an extra exactly zero expected-count entry. V2 ignores only exact zero entries; primary findings/results and numeric tolerances unchanged. Both audit versions, diagnostic and closed logs preserved.\n',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',writer_sha256=sha(__file__),report_sha256=sha(report),all_workers_closed_before_seal=True,guard_seconds=[g['seconds'] for g in guards],plain_language_complete=True,no_expansion_spelling_learning_or_native_recovery_claim=True))
n=seal('E279',report,'Arbitrary-expansion/finite-lexicon arithmetic qualifiedPASS under frozen auditv2:24fixtures/27190probability-count checks/36854paths/1365inverse sets/60EMupdates. Same-length whole-marker symmetry preserves ambiguity, posterior≤1/2 in declared example. Exact-zero-key audit failure preserved; no native/historical recovery.', ['src/statistics/wildcard_abbreviation_channel.py','tests/test_wildcard_abbreviation_channel.py'],'Source-free arbitrary substring-consumption channel with known marker/literal identities and closed source lexicon; no expansion spelling or native reading claim')
print(dict(status='sealed',paths=n))
