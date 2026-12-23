from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E480_preregistration.json');f=load('data/metadata/E480_completed_outputs_binding_v1.json')
verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E480_ANCHOR_REFINEMENT')
o=Path('results/E480/v1');assert not (o/'independent_anchor_audit.json').exists()
systems=load('results/E475/v1/selected_systems.json')
eligible=load(o/'complete_eligibility_ledger.json');records=load(o/'refinement_records.json')
assert len(eligible)==12;position=0;steps_checked=0;partitions_checked=0
for sid,system in enumerate(systems):
    case=load('results/E475/v1/system_'+str(sid).zfill(2)+'.json')['cases'][0]
    inclusion=case['status']=='COMPLETE' and bool(case['solutions'])
    assert eligible[sid]==dict(system_id=sid,name=system['name'],mode=system['mode'],
      search_status=case['status'],keys_returned=len(case['solutions']),eligible=inclusion,
      exclusion_reason=None if inclusion else 'CENSORED_OR_EMPTY_NOT_COMPLETE_SET')
    if not inclusion:continue
    record=records[position];position+=1
    assert record['system_id']==sid and record['name']==system['name'] and record['mode']==system['mode']
    keys=[dict(v) for v in case['solutions']];domain=set(keys[0])
    allqueries=load('results/E476/v1/system_'+str(sid).zfill(2)+'.json')
    queries=[v for v in allqueries if all(u in domain for u in v['encoded'])]
    true_index=case['solutions'].index(system['observed_truth_key'])
    for arm,actual in record['arms'].items():
        wrong=arm=='wrong_first_coherent_false';current=list(range(len(keys)));used=[];steps=[];falsekey=None
        stop='ANCHOR_CAP'
        for turn in range(8):
            if len(current)==1:stop='UNIQUE_MODEL_KEY';break
            possibilities=[]
            for q in queries:
                if q['source_word_index'] in used:continue
                groups={}
                for ki in current:
                    word=''.join(keys[ki][u] for u in q['encoded'])
                    groups.setdefault(word,[]).append(ki);partitions_checked+=1
                if len(groups)<2:continue
                possibilities.append((max(len(v) for v in groups.values()),-len(groups),
                                      q['source_word_index'],q,groups))
            if not possibilities:stop='NO_DISCRIMINATING_COVERED_QUERY';break
            chosen=sorted(possibilities,key=lambda v:v[:3])[0];q,groups=chosen[3:]
            if wrong and not steps:
                answers=[v for v in sorted(groups) if v!=q['truth']]
                if not answers:stop='NO_WRONG_ALTERNATIVE';break
                answer=answers[0];falsekey=groups[answer][0]
            elif wrong:answer=''.join(keys[falsekey][u] for u in q['encoded'])
            else:answer=q['truth']
            after=groups.get(answer,[])
            step=dict(step=turn+1,source_word_index=q['source_word_index'],encoded=q['encoded'],
              partition={k:groups[k] for k in sorted(groups)},worst_case_partition_size=max(map(len,groups.values())),
              oracle_answer=answer,actual_word=q['truth'],oracle_answer_correct=answer==q['truth'],
              before_key_indices=current,after_key_indices=after)
            steps.append(step);steps_checked+=1;current=after;used.append(q['source_word_index'])
            if not current:stop='NO_MODEL_KEY';break
        if len(current)==1:stop='UNIQUE_MODEL_KEY'
        expected=dict(initial_keys=len(keys),covered_query_pool=len(queries),steps=steps,
         remaining_key_indices=current,remaining_keys=len(current),stop_reason=stop,
         wrong_first_and_subsequent_coherent_false_oracle=wrong,false_oracle_key_index=falsekey,
         semantic_truth_not_established=True,truth_key_index=true_index,truth_retained=true_index in current,
         complete_unique_true=current==[true_index],complete_unique_wrong=len(current)==1 and true_index not in current)
        assert actual==expected
        if not wrong:assert true_index in current
        elif steps:assert true_index not in current
s=load(o/'summary.json');assert s['eligible']==position==len(records)
checks=dict(initially_ambiguous=sum(v['arms']['correct']['initial_keys']>1 for v in records),
 correct_unique=sum(v['arms']['correct']['complete_unique_true'] for v in records),
 correct_still_ambiguous=sum(v['arms']['correct']['remaining_keys']>1 for v in records),
 false_anchors_exercised=sum(bool(v['arms']['wrong_first_coherent_false']['steps']) for v in records),
 false_unique=sum(v['arms']['wrong_first_coherent_false']['complete_unique_wrong'] for v in records),
 false_still_ambiguous=sum(bool(v['arms']['wrong_first_coherent_false']['steps']) and
                          v['arms']['wrong_first_coherent_false']['remaining_keys']>1 for v in records))
assert all(s[k]==v for k,v in checks.items())
assert 'Ran 10 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
verify_bindings(f['bindings'])
dump(o/'independent_anchor_audit.json',dict(status='pass',eligible=position,excluded=12-position,
 steps_checked=steps_checked,candidate_query_predictions_checked=partitions_checked,
 selection_without_truth_and_literal_partitions_verified=True,
 coherent_false_oracle_not_independent_clues=True,native_values=False))
print(load(o/'independent_anchor_audit.json'))
