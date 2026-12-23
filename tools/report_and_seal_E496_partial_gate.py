from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E496_preregistration.json');f=load('data/metadata/E496_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E496/v1/summary.json');a=load('results/E496/v1/independent_memoized_audit.json');assert a['status']=='pass';check_guard('E496_KNOWN_PARTIAL_GATE');check_guard('E496_KNOWN_GATE_AUDIT')
all_counts=collections.Counter();full_counts=collections.Counter();later=0;full_later=0
for i in range(12):
 prior=load('results/E492/v1/case_'+str(i).zfill(2)+'.json')['input'];case=load('results/E496/v1/case_'+str(i).zfill(2)+'.json')
 for record in case['models'][1:]:
  assert record['classification']=='REJECTED_BY_COMPLETE_RELAXATION';idx=record['first_negative_index'];assert idx not in prior['source_word_indices'];unknown=not record['word_rows'][-1]['fully_known'];all_counts[unknown]+=1;later+=int(idx>max(prior['source_word_indices']))
  if prior['arm']=='FULL_SOURCE_DICTIONARY':full_counts[unknown]+=1;full_later+=int(idx>max(prior['source_word_indices']))
assert dict(all_counts)=={True:694,False:74} and dict(full_counts)=={True:229,False:27} and full_later==256 and later==768
dump(Path('results/E496/v1/coverage_role_audit.json'),dict(status='pass',all_rejected_alternatives=768,all_negatives_after_selected_six_words=768,partial_unknown_negatives=694,fully_bound_negatives=74,correct_dictionary_alternatives=256,correct_dictionary_partial_unknown_negatives=229,correct_dictionary_fully_bound_negatives=27,role_audit_added_after_main_gate_audit=True))
report='reports/E496_KNOWN_PARTIAL_KEY_DICTIONARY_GATE_REPORT.md'
Path(report).write_text('''# E496 — Additional words reject all retained false partial keys without supplied meanings

P1 actual partial-key controls pass every source word under the four correct full dictionaries:718Sanskrit,752Nepali,1178Hindi,904Marathi. These controls have known global completions. P2 all eight actual partial keys under misleading dictionaries are rejected. P3 additional source-order words reject all256 alternatives from correct-dictionary arms, with no change to their six original fitting words or dictionaries.

Across all arms, every one of768retained E492alternatives is rejected. All first contradictions occur after the six selected words and outside those selected indices. Importantly,694of768contradictions arise in words still containing unassigned units;74are fully bound dictionary misses. In the correct-dictionary subset,229of256are still partly unknown and27fully bound. Hindi correct-dictionary negatives first occur at indices8or10; Marathi at15. The gate did not need to know each additional word's intended meaning.

These findings concern known controls and a fixed literal dictionary/model. The positives only leave a possible relaxed word; they are not shared global completions. The alternatives were drawn from censored searches, so this does not enumerate every false key or estimate a population error rate. Modern UDHRtranslations are dependent and already exposedTRAIN. For an unknown manuscript, a dictionary missing genuine words can reject a genuine key; no language or native value is established.

Twelve scientific fixtures pass. Outputs frozen before independent memoized recursive matching, with no production lexical indexes or gate calls. The reference first agrees on551finite qualification cases, then780models/768alternatives and13,309natural word rows. Shared literal-string operations disclosed. A later explicitly retained role audit verifies unassigned-unit status and source-order positions; original frozen gate results remain unchanged.

Producerbody approximately7seconds/guard8.97; independentauditbody5.32/guard6.93seconds, no physical disk errors. No new native/protected exposure, images, model training, cloud or publication. E494continues its separately frozen audit unchanged. Next integrate only sound complete negatives into a separately qualified forward-checking search, then retest the full known word set. This is a useful method improvement, not a Voynich decipherment.

## Plain-language explanation

**Question.** Can later words reject a key that looked convincing on the original six words, even when some symbols remain unread?

**Approach.** We tested every retained alternative and the real partial keys against all words in their known sources, using dictionary possibilities rather than supplied word meanings.

**Findings.** All768alternatives fail on additional words. The real partial keys survive every word with the correct dictionaries. Most contradictions appear before the whole word is assigned.

**Limitations.** These are known-text controls. An incomplete or wrong dictionary would make the test unfair to an unknown manuscript, and passing would still not prove a correct key.

**Next step.** Use these safe contradictions earlier during search, then check whether that actually helps recover a known key.
''',encoding='utf8')
dump(Path('results/E496/retention_validation.json'),dict(status='pass_known_necessary_gate',actual_full_dictionary_controls_pass=4,misleading_actual_controls_refused=8,retained_alternatives_refused=768,partly_unknown_refusals=694,correct_dictionary_alternatives_refused=256,correct_dictionary_partly_unknown_refusals=229,no_native_language_evidence=True))
print(dict(sealed=seal('E496',report,'E496 all768retainedknownalternatives fail additionalwords,694stillpartlyunknown;fouractualpartialkeys pass correctfullsources. Independent780models/13309rows agree; no native translation.', ['src/statistics/partial_dictionary_relaxation.py','tests/test_partial_dictionary_relaxation.py','tools/E496_independent_relaxed_match.py'],'Already-exposed known necessary dictionary constraints, censored alternatives not population error rate',bindings)))
