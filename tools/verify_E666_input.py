from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E666_'+n+'.json')['bindings'])
check_guard('E666_ORACLE_INFORMATION_CASE_PREPARATION')
out=Path('results/E666/v1/INPUT');answers={(r['control_id'],r['source_sequence_index']):r['word'] for r in read('results/E662/v1/CONTROLS/TRUTH_ONLY/probe_answers.jsonl.gz')}
bases=[c for c in load('results/E664/v1/INPUT/cases_without_answers.json') if c['resource']=='DESIGN_ONLY'];oracles=load(out/'oracle_information_AUDIT_ONLY.json');cases=load(out/'cases_without_paired_labels.json');links=load(out/'linked_strict_references.json');ci=0
for base,oracle,link in zip(bases,oracles,links,strict=True):
    assert oracle['base_case_id']==base['case_id'] and oracle['control_id']==base['control_id']
    learning=read(base['learning_path']);lex=set(load(base['dictionary_path']));expected=[];inside=[];outside=[];outsideN=0;refs=set()
    for i,r in enumerate(learning):
        assert r['word_id']==i and not refs&set(r['source_sequence_indices']);refs.update(r['source_sequence_indices']);values={answers[base['control_id'],j] for j in r['source_sequence_indices']};assert len(values)==1;word=next(iter(values));present=word in lex
        expected.append(dict(word_id=i,source_sequence_indices=r['source_sequence_indices'],plaintext_word_AUDIT_ONLY=word,in_resource=present));(inside if present else outside).append(i)
        if not present:outsideN+=len(r['source_sequence_indices'])
    info=oracle['information'];assert info==dict(missing_type_budget=len(outside),in_resource_word_ids=inside,outside_word_ids=outside,native_word_types=len(learning),source_occurrences=len(refs),outside_occurrences=outsideN,oracle_rows_AUDIT_ONLY=expected,not_available_for_native_decipherment=True)
    for arm in ['COUNT_ONLY','MEMBERSHIP_ORACLE']:
        c=cases[ci];ci+=1
        assert c==dict(case_id=base['case_id']+'_'+arm,base_case_id=base['case_id'],control_id=base['control_id'],seed_clues=base['seed_clues'],arm=arm,seed_bindings=base['seed_bindings'],unit_inventory=base['unit_inventory'],alphabet=base['alphabet'],max_expansion=base['max_expansion'],dictionary_path=base['dictionary_path'],learning_path=base['learning_path'],learning_word_types=base['learning_word_types'],omission_budget=len(outside) if arm=='COUNT_ONLY' else None,lexical_constraint_word_ids=list(range(len(learning))) if arm=='COUNT_ONLY' else inside,lexically_unconstrained_word_ids=[] if arm=='COUNT_ONLY' else outside,oracle_information_supplied=True,paired_word_labels_and_teacher_values_omitted=True)
    assert link==dict(base_case_id=base['case_id'],frozen_strict_result_path=f"results/E664/v1/EXTENSION/cases/{base['case_id']}.json",linked_not_rerun=True) and load(link['frozen_strict_result_path'])['result']['status']=='MODEL_EXCLUDED'
assert ci==12 and len(oracles)==6 and load(out/'summary.json')['fixtures']==8
dump(out/'independent_input_audit.json',dict(all_complete=True,status='pass_oracle_counts_masks_all_original_word_refs_and_label_separation',fixtures=8,new_cases=12,linked_strict_cases=6,no_adapter_import=True,oracle_assistance_explicit=True));print(dict(cases=12))

