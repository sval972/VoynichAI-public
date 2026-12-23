from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E480_preregistration.json');f=load('data/metadata/E480_completed_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E480_ANCHOR_REFINEMENT');check_guard('E480_ANCHOR_AUDIT')
s=load('results/E480/v1/summary.json');a=load('results/E480/v1/independent_anchor_audit.json')
assert a['status']=='pass'
records=load('results/E480/v1/refinement_records.json')
ambiguous=[v for v in records if v['arms']['correct']['initial_keys']>1]
assert len(ambiguous)==1
r=ambiguous[0];correct=r['arms']['correct'];wrong=r['arms']['wrong_first_coherent_false']
assert correct['initial_keys']==56 and correct['remaining_keys']==2
assert wrong['remaining_keys']==1 and not wrong['truth_retained']
assert len(correct['steps'])==len(wrong['steps'])==4
assert [v['oracle_answer_correct'] for v in wrong['steps']]==[False,True,True,True]
table='| Source word index | Correct-answer retained keys | False-first retained keys |\n|---:|---:|---:|\n'
for c,w in zip(correct['steps'],wrong['steps']):
    assert c['source_word_index']==w['source_word_index']
    table+='| '+str(c['source_word_index'])+' | '+str(len(c['after_key_indices']))+' | '+str(len(w['after_key_indices']))+' |\n'
report='reports/E480_COMPLETE_KEY_ANCHOR_REFINEMENT_REPORT.md'
Path(report).write_text('''# E480 — Correct anchors can leave ambiguity while a wrong anchor creates false precision

Five complete correct-crib systems were eligible; seven censored systems were explicitly excluded from complete-set refinement. Four eligible systems already had one correct key and made no new query. The sole ambiguous system, Sanskrit BASE_MARK, began with56keys and81covered continuation-word queries.

Four correct additional anchors reduced the key set56→12→6→4→2. The true key remains. The procedure stopped because none of the81covered eligible queries distinguished the final pair, not because it exhausted the eight-anchor cap. This is ambiguity under that declared query pool, not a universal impossibility of resolving the key.

A deliberately wrong first answer instead reduced56→6→3→2→1, leaving a unique wrong key. Under the preregistered coherent-false-oracle rule, subsequent answers came from the first retained false key. In this concrete example those three later answers happened to equal the actual words. They were not independently obtained clues, and this conditional result is not a natural false-decipherment rate.

'''+table+'''

The first chosen word index485has actual literal reading “गमनागमनस्य”; the wrong answer is “गमपनागमपनस्य”. Subsequent selected indices32,53,399have identical oracle/actual strings in both arms. The query selector did not consult those answers before choosing: it minimized the largest candidate partition, then maximized the number of different predictions, then used source index for ties. Every full partition and retained-key index is preserved.

This supports the practical value of independently verified word anchors while showing their limits. Several correct full words can leave unit-expansion ambiguity, and a mistaken first identification can yield a more precise but false answer. A unique key conditional on supplied words does not independently certify those words, physical units or meanings. These known-text controls do not refute a particular manuscript plant/month hypothesis or demonstrate a native language.

Ten fixtures passed. Independent audit reconstructed all eligibility, selection rules and literal partitions, checking8refinement steps and11,845candidate/query predictions. The same immutable candidate sets and reference TRAIN words are reused; this is internal computational validation, not a blind oracle or fresh corpus evaluation. No new key search or favored-key fitting occurred.

Outputs were bound before audit. Producer body0.27seconds; guarded production/audit3.00/3.05seconds, no physical storage events. No native/protected text, image views, language claims, model training, GPU, network or Azure resources.

Next inspect why the final two correct-answer keys cannot be separated within the fixed covered-query pool, then seek independent physical/semantic anchors. Any broader query scope must be separately registered and cannot retroactively make the original result unique.

## Plain-language explanation

**Question.** Do extra known words make an ambiguous decoding reliable?

**Approach.** We selected informative words using the competing keys' predictions, then supplied either correct answers or one deliberately wrong first answer.

**Findings.** Correct clues left two possible keys. The wrong first clue led to one wrong key, even though the later supplied answers happened to match the real words.

**Limitations.** This is a constructed known-text control. The later false-oracle answers were generated coherently, not independently identified from pictures. It cannot say that a manuscript clue is wrong.

**Next step.** Require independent support for a clue and new predictions; do not let a unique fit certify its own starting guesses.

[Protocol](../experiments/E480_COMPLETE_KEY_ANCHOR_REFINEMENT_PROTOCOL.md), [complete records](../results/E480/v1/refinement_records.json), [independent audit](../results/E480/v1/independent_anchor_audit.json).
''',encoding='utf8')
dump(Path('results/E480/retention_validation.json'),dict(status='pass_complete_key_refinement_controls',
 eligible=5,excluded=7,ambiguity_case_correct_remaining=2,false_first_unique_wrong=1,
 wrong_oracle_later_answers_happen_to_match_truth=3,independent_oracle_or_native_truth=False))
print(dict(sealed=seal('E480',report,
 'E480 four correct extra anchors reduce56keys to2; a false first anchor yields1wrong key, with later coherent answers coinciding with truth. Ten fixtures/all8steps and11,845predictions audited. No native clue refuted.',
 ['src/statistics/complete_key_anchor_refinement.py','tests/test_complete_key_anchor_refinement.py'],
 'Complete known-key-set anchor refinement and conditional false precision; no native meaning inference',bindings)))
