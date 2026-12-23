from pathlib import Path
from itertools import product
from collections import Counter
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.E687_independent_copy import decode
from tools.E660_independent_powers import verify_feature_coverage,power
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in Path('data/metadata').glob('E687*.json'):
    d=load(p)
    if 'bindings' in d:verify_bindings(d['bindings'])
check_guard('E687_EXHAUSTIVE_RESET_COPY_CONTROLS');check_guard('E687_TRAIN_RESET_COPY_NECESSITIES');models=load('results/E687/v1/QUALIFICATION/models.json');assert len(models)==1344
chunks=[''.join(x) for n in [1,2] for x in product('ABC',repeat=n)];expectedmaps=[dict(zip('ab',v,strict=True)) for v in product(chunks,repeat=2)]+[{'a':None,'b':v} for v in chunks]+[{'a':v,'b':None} for v in chunks];expectedsets=[[c for c,on in zip('ABC',flags,strict=True) if on] for flags in product([False,True],repeat=3)];assert models==[dict(model_id=i,key=k,eligible=s) for i,(k,s) in enumerate((k,s) for k in expectedmaps for s in expectedsets)]
roots=[''.join(x) for n in range(1,6) for x in product('ab',repeat=n)];questions=0;counts=Counter()
with gzip.open('results/E687/v1/QUALIFICATION/all_control_questions.jsonl.gz','rt',encoding='utf8') as f:
    for model in models:
        for root in roots:
            base=decode(root,model['key'],set(model['eligible']))
            for exponent in [2,3,4]:
                q=json.loads(next(f));assert q['model_id']==model['model_id'] and q['root']==root and q['exponent']==exponent and q['base_result']==base;full=decode(root*exponent,model['key'],set(model['eligible']));assert q['result']==full;counts[full['status']]+=1;questions+=1
                if base['status']=='DEFINED':
                    assert full['status']=='DEFINED' and full['text']==base['text']*exponent and full['final_memory']==base['final_memory'];assert len(root*exponent)<=len(full['text'])<=2*len(root*exponent)
                    # Every alternative incoming memory is erased before any COPY.
                    for incoming in ['A','B','C']:assert decode(root,model['key'],set(model['eligible']),incoming)==base
                else:assert full['status']=='UNDEFINED_COPY_CONTEXT' and full['failed_position']==base['failed_position']
    assert f.read()==''
assert questions==249984;summary=load('results/E687/v1/QUALIFICATION/summary.json');assert summary['counts']==dict(counts) and summary['status']=='COMPLETE'
carry=decode(':b:b',{':':None,'b':'B'},{'B','C'},'C');single=decode(':b',{':':None,'b':'B'},{'B','C'},'C');assert carry['text']=='CBBB' and carry['text']!=single['text']*2 and power(carry['text'])['maximal_exponent']==1
print(dict(control_questions=questions,controls=dict(counts)),flush=True)
native=read('results/E671/v1/INPUT/native_types.jsonl.gz');rows=read('results/E687/v1/NATIVE/all_type_unit_references.jsonl.gz');inventories=load('results/E687/v1/NATIVE/initial_unit_inventories.json');assert len(rows)==2*len(native)==12632 and len(inventories)==8;split=load('data/metadata/folio_split.json')
for j,r in enumerate(rows):
    parent=native[j//2];rep='EVA_CODEPOINT' if j%2==0 else 'STA_FORMAL';assert r['parent_E671_row']==j//2 and r['representation']==rep and r['units']==(list(parent['word']) if j%2==0 else parent['formal_units'])
    for field,newfield in [('word','word'),('occurrences','occurrences'),('E670_type_index','type_index'),('references','references'),('cohort','cohort'),('source_id','source_id')]:assert r[newfield]==parent[field]
    for ref in r['references']:assert split[ref['folio_group']]['split']=='train'
for group in inventories:
    selected=[r for r in rows if (r['cohort'],r['source_id'],r['representation'])==(group['cohort'],group['source_id'],group['representation'])];units=sorted({u for r in selected for u in r['units']});out=[]
    for u in units:
        initial=[r for r in selected if r['units'][0]==u];out.append(dict(unit=u,containing_type_count=sum(u in r['units'] for r in selected),weighted_unit_positions=sum(r['occurrences']*r['units'].count(u) for r in selected),initial_type_count=len(initial),initial_occurrences=sum(r['occurrences'] for r in initial),initial_type_indices=sorted(r['type_index'] for r in initial)))
    absent=[u['unit'] for u in out if u['initial_type_count']==0];starts=[u['unit'] for u in out if u['initial_type_count']>0];assert group['inventory']==dict(type_rows=len(selected),units=out,not_initially_observed_units=absent,observed_initial_units=starts,operator_candidate_list_is_necessary_only=True);assert group['required_observed_COPY0_not_excluded_by_initial_position']==bool(absent)
transfers=load('results/E687/v1/NATIVE/all_144_collision_coverage_transfers.json');assert len(transfers)==144;transcounts={};seen=set()
for r in transfers:
    q=r['question'];assert q['question_id']==r['parent_question'] and q['family']=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS' and r['parent_question'] not in seen;seen.add(r['parent_question']);assert sha(r['parent_path'])==r['parent_sha256'];old=load(r['parent_path']);assert old['question']==q and old['result']==r['old_result'] and old['no_feature_neighbor_word_types']==r['unsupported_word_types'];th={tuple(x['feature']):x['types'] for x in q['target_feature_counts']};sh={tuple(x['feature']):x['types'] for x in q['source_feature_counts']};verify_feature_coverage(th,sh,q['L'],r['old_result']);excluded=bool(r['old_result']['unsupported_target_features']);assert r['COPY0_status']==('COPY0_NECESSARY_FEATURE_EXCLUDED' if excluded else 'COPY0_WEAK_FEATURE_PASS');transcounts.setdefault(q['cohort'],Counter())[r['COPY0_status']]+=1
ns=load('results/E687/v1/NATIVE/summary.json');assert ns['counts_by_cohort']=={k:dict(v) for k,v in transcounts.items()}
audit=dict(all_complete=True,sourcefree_models=1344,sourcefree_questions=questions,defined=counts['DEFINED'],undefined=counts['UNDEFINED_COPY_CONTEXT'],incoming_memory_independence_checked_on_every_defined_control=True,cross_boundary_counterexample=carry['text'],native_source_rows=6316,native_unit_rows=12632,inventories=8,transferred_collision_cells=144,all_initial_unit_support_and_TRAIN_memberships_verified=True,no_producer_decoder_inventory_imports=True,old_UD_matching_not_transferred=True,lemma_scope='Word-reset immediate eligible copy plus fixed nonempty literals; not arbitrary stateful encodings')
dump(Path('results/E687/v1/independent_audit.json'),audit);dump(Path('results/E687/v1/cross_boundary_counterexample.json'),dict(key={':':None,'b':'B'},eligible=['B','C'],incoming='C',root=':b',root_output=single['text'],root_squared_output=carry['text'],squared_root_output=single['text']*2,undefined_under_reset=True));print(audit)
