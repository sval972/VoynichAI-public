from pathlib import Path
import sys,itertools,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E581_reference_query_oracle import possible
from src.statistics.finite_cylinder_cover import cylinder_covered
for p in ['data/metadata/E581_preregistration.json','data/metadata/E581_input_freeze.json','data/metadata/E581_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E581_LAZY_KNOWN_CONTROL_TRANSFER');out=Path('results/E581/v1');models=load(out/'models.json');summary=load(out/'summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['queries']==12780
decisions={}
for path in summary['decision_batches']:
    for row in load(path):
        identity=(row['model_name'],row['query_id']);assert identity not in decisions;decisions[identity]=row['result']
values=[''.join(v) for n in range(1,8) for v in itertools.product('01',repeat=n)];checked=0;prior_complete=0;prior_unknown=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);reference_unknown=0;witnesses=0;model_rows=[]
for model in models:
    experiment=model['source_experiment'];case=model['source_case'];spec=load('results/'+experiment+'/v1/solver_inputs.json')[case];pack=load(model['input_path']);assert pack['model']==spec;words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));original=load('results/'+experiment+'/v1/case_'+str(case)+'_readings.json');family=load('results/'+experiment+'/v1/case_'+str(case)+'_families.json');oracle=load('results/'+experiment+'/v1/case_'+str(case)+'_independent_relations.json');assert oracle['status']=='COMPLETE';cover=oracle['families'];expected=[]
    expected.append(('BASE',[], 'POSSIBLE' if family['families'] else ('IMPOSSIBLE' if family['status']=='COMPLETE' else 'UNKNOWN_CENSORED')))
    for r in original['marginals']:expected.append(('MARGINAL',[(list(words[r['word_index']]),raws[r['raw_type_index']])],r['result']['status']))
    for r in original['joint_vectors']:expected.append(('JOINT',[(list(words[wi]),raw) for wi,raw in zip(r['word_indices'],spec['observed_occurrences'])],r['result']['status']))
    if original.get('old_sequence_rechecks'):
        old_id=1 if spec['encoder']=='UNIQUE_SUFFIX' else 3;sequence=load('results/E578/v1/solver_inputs.json')[old_id]['observed_occurrences']
        for r in original['old_sequence_rechecks']:expected.append(('OLD_SEQUENCE',[(list(words[wi]),raw) for wi,raw in zip(r['word_indices'],sequence)],r['result']['status']))
    assert len(expected)==model['queries']==len(pack['queries']);references=load(out/'audit_references'/(model['model_name']+'.json'));model_counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0)
    for q,(kind,constraints,prior),ref in zip(pack['queries'],expected,references):
        assert q['kind']==kind and q['constraints']==[[w,raw] for w,raw in constraints] and ref['query_id']==q['query_id'] and ref['prior_status']==prior;result=decisions[(model['model_name'],q['query_id'])];answer=possible(cover,constraints,7);checked+=1;counts[result['status']]+=1;model_counts[result['status']]+=1
        if answer is None:reference_unknown+=1
        elif result['status']!='UNKNOWN_CENSORED':assert result['status']==('POSSIBLE' if answer else 'IMPOSSIBLE')
        if prior=='UNKNOWN_CENSORED':prior_unknown[result['status']]+=1
        elif result['status']!='UNKNOWN_CENSORED':assert result['status']==prior;prior_complete+=1
        if result['status']=='POSSIBLE':
            witnesses+=1;w=result['witness'];key=dict(w['bindings']);assert set(key)<=set(range(8)) and len(key)==len(w['bindings']) and len(set(key.values()))==len(key) and all(v in values for v in key.values());assert w['unassigned_units']==[u for u in range(8) if u not in key];assert w['full_completion_count']==math.perm(254-len(key),8-len(key));certain=[[i for i,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for raw in raws];assert all(certain) and certain==w['certain_lexical_witness_indices'];assert all(''.join(key[u] for u in word)==raw for word,raw in constraints);assert cylinder_covered(w['bindings'],cover,list(range(8)),values)['status']=='COVERED'
        elif result['status']=='IMPOSSIBLE':assert result['negative_certificate'] is not None and result['witness'] is None
    model_rows.append(dict(model=model['model_name'],queries=len(expected),counts=model_counts));print(model_rows[-1],flush=True)
assert checked==12780==len(decisions) and counts==summary['query_counts'] and sum(prior_unknown.values())==225 and 'Ran 8 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8')
dump(out/'independent_known_transfer_audit.json',dict(status='audited_known_lazy_query_transfer',P1=True,P2=reference_unknown==0,P3=True,P4=True,P5=True,queries=checked,prior_complete_answers_agree=prior_complete,prior_unknown_revisited=prior_unknown,new_query_counts=counts,reference_unknown=reference_unknown,positive_completion_cylinders_checked=witnesses,models=model_rows,no_production_lazy_family_or_equation_solver_import=True,no_native_claim=True));print(dict(status='AUDITED',queries=checked,prior_unknown=prior_unknown,counts=counts))
