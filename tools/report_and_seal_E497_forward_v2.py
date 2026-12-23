from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E497_preregistration.json');c=load('data/metadata/E497_fixture_correction_v2.json');f=load('data/metadata/E497_output_binding_v2.json');bindings={**p['bindings'],**c['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E497/v2/summary.json');a=load('results/E497/v2/independent_finite_depth_audit.json');assert a['status']=='pass';check_guard('E497_FORWARD_QUALIFICATION_V2');check_guard('E497_FORWARD_AUDIT_V2');failed=load('logs/storage_resume_2026_10_03/E497_FORWARD_QUALIFICATION_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events']
report='reports/E497_FORWARD_DICTIONARY_SEARCH_QUALIFICATION_REPORT.md'
Path(report).write_text('''# E497 — Forward-pruned search passes qualification after a preserved fixture correction

P1 complete finite key sets equal independent enumeration:14cases,10complete/four censored,23returned keys checked against600whole codebooks. P2 node/word/solution/gate caps remain uncertified. P3 initial impossible constraints yield complete zero and a1,200-occurrence compound case completes with its sole key. Main search retains all duplicate occurrences; only the derived forward-check view shares identical constraints. Thirteen corrected fixtures pass, including cache eviction, Unicode, injectivity and depth.

The solver rejects a new partial assignment only when E495's complete negative proves that an affected word has no dictionary possibility. Relaxed positives are not completions. Main key injectivity remains separate. Static unit/repetition sets and bounded derived caches improve execution without changing literal evidence. Gate calls add computational work; equal node caps do not imply equal CPU budgets.

The first registered fixture incorrectly expected no key for rows[0,0]/[0,1]and dictionary{aa,ab}. Key0→a,1→b plainly fits. Initial qualification stopped at that assertion before generating experiment cases. Original failed suite, entrypoint, stderr and clean failed guard preserved; separately frozen outcome-informed v2 corrects the expectation and adds an injective-negative test. Solver, original cases and bounds unchanged. Historical v1 is a known failed suite; v2 is the current executable verification edition. This was a specification error, not disk damage or a scientific contradiction of the model.

Corrected outputs frozen before independent finite/mathematical audit. Prior E495/E496 predicate qualification linked; the finite whole-key oracle calls no search. Corrected producerbody2.12seconds/guard4.95, auditguard3.04seconds, no physical storage errors. Zero natural/native/protected data, images, model training or cloud resources. Next separately retest exactE494known718-word inputs with forward checking and explicit gate bounds; retain all old search failures.

## Plain-language explanation

**Question.** Can safe partial-key contradictions be used during search without discarding real solutions?

**Approach.** We integrated the verified check and tested complete small cases, unfinished searches and a long repeated-word case.

**Findings.** All complete answer sets match independent enumeration. A mistaken test expectation was corrected in a preserved new edition; the solver did not need changing.

**Limitations.** This qualifies the method on small cases, not Voynich meanings or larger-text recovery. Passing a relaxed check still proves little; only safe negatives prune.

**Next step.** Retest the same whole known text and dictionary controls to see whether early pruning makes a practical difference.
''',encoding='utf8')
dump(Path('results/E497/retention_validation.json'),dict(status='pass_forward_qualification_fixture_v2',original_fixture_failure_preserved=True,solver_unchanged_after_failure=True,corrected_fixtures=13,cases=14,complete=10,censored=4,independent_codebooks=600,deep_main_occurrences=1200,no_natural_or_native_data=True))
print(dict(sealed=seal('E497',report,'E497 forward search passes14finitecases/600codebooks and1200duplicates after explicit preserved wrong-test expectation correction;13v2fixtures, solverunchanged. No native values.', ['src/statistics/unit_expansion_dictionary_forward.py','src/statistics/partial_dictionary_relaxation.py','tests/test_unit_expansion_dictionary_forward.py','tests/test_unit_expansion_dictionary_forward_v2.py','tests/test_unit_expansion_dictionary.py'],'Finite sound forward-pruning qualification; original fixture failure and outcome-informed corrected edition retained',bindings)))
