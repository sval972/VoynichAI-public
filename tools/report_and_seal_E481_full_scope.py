from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E481_preregistration.json');f=load('data/metadata/E481_completed_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E481_FULL_SOURCE_PREDICTIONS');check_guard('E481_FULL_SOURCE_AUDIT')
s=load('results/E481/v1/summary.json');a=load('results/E481/v1/independent_full_source_audit.json')
assert a['status']=='pass' and s['P3']=='FAIL_NO_NON_ANCHOR_COUNTEREXAMPLE'
c=s['arms']['correct'];w=s['arms']['wrong_first_coherent_false']
assert c['full_covered_source_key_fits']==[True,True] and w['full_covered_source_key_fits']==[False]
assert c['non_anchor_covered']==w['non_anchor_covered']==78
assert c['non_anchor_true_not_in_candidates']==w['non_anchor_true_not_in_candidates']==0
report='reports/E481_COMPLETE_SOURCE_WORD_PREDICTION_REPORT.md'
Path(report).write_text('''# E481 — Other-word agreement does not catch this false-anchor key

The preregistered prediction that the false key would fail on at least one covered non-anchor word is FALSE. Across all718stored source words, excluding the12original crib indices and4additional anchor indices leaves702non-anchor occurrences. Only78are covered by the observed unit domain; both correct-anchor keys and the unique false-anchor key read all78correctly. The other624non-anchor words abstain because they contain unseen units.

Both correct-anchor keys remain compatible with every covered source word. Broadening beyond the former length filter adds only one covered non-anchor occurrence and does not separate them. The original E480bounded result therefore remains two keys; this separate full-source scope does not make it unique.

The false key is not compatible with every covered source word when the real anchor readings are included. Its disputed anchor contradicts source truth, as already constructed in E480. The striking result is that additional covered non-anchor agreement fails to expose the error here. Those predictions can validate the parts of a key used in their contexts while leaving the disputed part untested or masked.

This is a reused known reference TRAIN control, not fresh validation, a natural false-decipherment probability or a manuscript example. The false initial answer was deliberately constructed, and later oracle answers were supplied coherently. Complete search, new word indices and exact agreement alone do not guarantee that a test probes every disputed unit. Duplicate words and translations remain dependent.

Fourteen correctness fixtures pass. The independent audit reconstructs all718source ordinals, anchor roles, length-scope flags, prediction sets, coverage and source compatibility, including282direct key/word checks. No new inference or key extension was performed. Every abstention and the failed P3prediction remain recorded.

Outputs were bound before audit. Producer body0.23seconds; guarded production/audit2.98/3.05seconds, no physical storage events. No native/protected text, images, model training, GPU, network or Azure resources.

Next identify which differing key values are absent from successful queries and which differences cancel at internal boundaries. Register that diagnostic separately; do not select a different prediction subset to turn this failure into success.

## Plain-language explanation

**Question.** Would checking more words catch the wrong key produced by a bad first clue?

**Approach.** We checked the entire known source, keeping the original clues separate and refusing words with unfamiliar units.

**Findings.** The wrong key still read all78other covered words correctly. It remained wrong at the disputed clue, while624other words could not be tested.

**Limitations.** This is a constructed control, not a manuscript translation. Successful checks may fail to exercise the exact part of a key that is mistaken.

**Next step.** Check which key differences those successful words actually test, including differences hidden at unit boundaries.

[Protocol](../experiments/E481_COMPLETE_SOURCE_WORD_PREDICTION_PROTOCOL.md), [all words](../results/E481/v1/complete_source_word_ledger.json), [independent audit](../results/E481/v1/independent_full_source_audit.json).
''',encoding='utf8')
dump(Path('results/E481/retention_validation.json'),dict(status='pass_execution_failed_false_key_prediction',
 non_anchor_covered=78,false_key_non_anchor_errors=0,non_anchor_abstentions=624,
 correct_keys_full_covered_compatible=2,native_truth_or_fresh_validation=False))
print(dict(sealed=seal('E481',report,
 'E481 P3fails: false unique key reads all78covered non-anchor words correctly;624abstain. Both correct-anchor keys fit every covered source word. All718records/282key predictions audited; not native validation.',
 ['tools/E481_source_word_role.py','tests/test_E481_source_word_role.py'],
 'Complete known-source covered-word diagnostic with retained failure to expose false anchor',bindings)))
