from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E534_preregistration.json')
bindings={**p['bindings'],**load('data/metadata/E534_solver_input_binding_v1.json')['bindings'],**load('data/metadata/E534_output_binding_v1.json')['bindings']}
verify_bindings(bindings)
s=load('results/E534/v1/full_inference_summary.json')
a=load('results/E534/v1/independent_full_fixed_unit_audit.json')
assert a['status']=='pass' and a['toy_relabel_cases_checked']==3072
assert s['complete_presentations']==4 and s['complete_key_sets_equal']
assert all(r['solutions']==2 and r['unanimous_positions']==715 and r['varying_positions']==3 and r['wrong_unanimous_positions']==0 for r in s['presentations'])
for tag in ['E534_RELABEL_QUALIFICATION_INPUT_FREEZE','E534_FULL_FIXED_UNIT_INFERENCE','E534_INDEPENDENT_FULL_RELATIONAL_AUDIT']:check_guard(tag)
report='reports/E534_COMPLETE_KNOWN_UNIT_INFERENCE_REPORT.md'
assert not Path(report).exists()
Path(report).write_text('''# E534 — Complete inference with a supplied unit rule leaves two readings

The complete known-source constraint problem has exactly **two** keys under the additional supplied BASE_MARK grouping rule. Four presentations, with independently permuted cipher and dictionary surrogate labels, return the same decoded set. Both registered predictions hold: the known actual key and the previously constructed E500 countermodel occur, and complete sets agree across label presentations. The solver never receives the actual key, its intended word order, or the countermodel.

The two readings agree on 715 of 718 original word positions; all those unanimous literal words agree with the audit-only source. They differ at zero-based positions 295, 444 and 447. Units 58/59 exchange the literal values `ड` and `डं`, producing alternatives `दण्ड` and `दण्डं`. No grammar or intended meaning is certified. The complete set honestly retains this ambiguity rather than selecting the first returned solution. The 715/718 number is a result for a known constructed control, **not a percentage of Voynich deciphered**.

## Scope and evidence

The input has 718 original occurrences, 473 distinct query types and 473 supplied literal vocabulary words, with 219 observed unit types. All occurrences and duplicate-constraint mappings remain intact. E468's synthetic generator supplies the unit rule: each non-mark base plus following Unicode marks forms a unit. E533 showed that all 80 previously returned general-expansion wrong keys violate that stronger rule; neither those earlier results nor E522's contextual-ranking failure is revised. The new inference is over a narrower model family, not a successful contextual rescue or evidence that Voynich uses these units.

Four searches each complete at 476 nodes in 113.16–113.84 seconds; total execution is about 455 seconds. These are four presentations of one problem, not four independent text samples. All 3,072 relabeled finite toy cases pass their equivalence checks. A separately implemented fixed-order relation join independently enumerates the same two full keys in all four presentations and replays every word-reading ledger. The audit checks all 3,072 toy cases too, and completes in about 1.64 seconds. No fair speed benchmark is claimed: the search procedures and their overhead differ.

The omitted-word diagnostic has 473 distinct queries but only 472 dictionary types. Under a bijection of fixed units, distinct unit sequences remain distinct, so this restricted closed-vocabulary problem is inconsistent by cardinality alone. That is an exact finite contradiction, not an open-world missing-answer detector, calibrated abstention rule, or language rejection.

Completeness matters: because the known actual key lies in the complete set, unanimous readings are conditionally correct. E499's partial-list agreement had included wrong words, and remains a counterexample to treating truncated agreement as confidence. For an unknown manuscript, we do not know that the right family, primitive units, language or vocabulary is present. Even here, correct representation and dictionary constraints leave a residual symmetry.

The legacy source is the complete registered REFERENCE_TRAIN section, not the complete original translation. Four uncertainty markers and the preserved punctuation/word-view differences remain documented in E513/E519/E520. No normalization, spelling repair, protected text, new native image view, model training, GPU or Azure occurred. Storage guards close cleanly. E532's separately notified compressed-byte acquisition supplies no input to this experiment.

## Next research decision

Explain the surviving symmetry and determine which correspondences follow from word/unit structure alone. A separately registered structural refinement can test whether the exact dictionary induces unique unit signatures except for an interchangeable pair. This may offer a clearer certificate and a cheaper inference route for this closed problem. Before any native application, independently grounded physical units and realistic vocabulary coverage are still required; do not reopen the excluded native finite family merely to find an attractive fit.

## Plain-language explanation

**Question.** If we tell the program the correct way a known test cipher groups letters, can it recover the reading without being given the answer?

**Approach.** We supplied the grouping rule and a dictionary, searched all compatible possibilities, changed the arbitrary labels to check for shortcuts, and checked the result with a second method.

**Findings.** Exactly two answers fit. They agree on 715 words and disagree on three. The correct answer is one of the two; the method correctly leaves those three positions unresolved.

**Limitations.** This is a reference cipher whose construction we know. We do not yet know the corresponding rule or dictionary for Voynich. The result therefore improves a research tool, not our ability to read the manuscript directly.

**Next step.** Identify why those two answers remain interchangeable, while separately obtaining the exact manuscript images needed to investigate physical writing units.
''',encoding='utf8')
dump(Path('results/E534/retention_validation.json'),dict(status='pass_complete_conditional_known_unit_family',complete_presentations=4,complete_model_keys=2,unanimous_word_positions=715,varying_positions=3,wrong_unanimous_positions=0,toy_relabels=3072,not_native_accuracy=True))
print(dict(sealed=seal('E534',report,'E534 complete known-unit inference and independent relation join agree on exactly2keys across4label presentations:715/718unanimous correct,3ambiguous. Supplied BASE_MARK/dictionary only, not native decipherment;3072toy relabels audited.', ['src/statistics/lexical_surrogate_relabel.py','tests/test_lexical_surrogate_relabel.py','src/statistics/segmented_lexical_adapter.py','tests/test_segmented_lexical_adapter.py'], 'Complete conditional known-encoder inference, label invariance and honest residual ambiguity; not native translation',bindings)))
