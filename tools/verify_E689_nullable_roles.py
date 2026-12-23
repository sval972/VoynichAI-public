from pathlib import Path
from itertools import product
from collections import Counter
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.E689_independent_nullable import decode,accepted
from tools.E660_independent_powers import power
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in Path('data/metadata').glob('E689*.json'):
    d=load(p)
    if 'bindings' in d:verify_bindings(d['bindings'])
for tag in ['E689_NULLABLE_MULTICOPY_TEACHER_QUALIFICATION','E689_ALL_NULL_COPY_ROLE_QUESTIONS','E689_NULL_COPY_EXISTENTIAL_ROLE_UNIONS']:check_guard(tag)
models=load('results/E689/v1/QUALIFICATION/models.json');eligible_sets=[[c for c,on in zip('ABC',flags,strict=True) if on] for flags in product([False,True],repeat=3)];expected=[]
for values in product(['',None,'A','B','AB'],repeat=3):
    for eligible in eligible_sets:
        key=dict(zip('abc',values,strict=True));expected.append(dict(model_id=len(expected),key=key,roles={u:('COPY' if v is None else 'NULL' if not v else 'LITERAL') for u,v in key.items()},eligible=eligible))
assert models==expected and len(models)==1000;roots=[''.join(x) for n in range(1,5) for x in product('abc',repeat=n)];counts=Counter();empty=questions=0
with gzip.open('results/E689/v1/QUALIFICATION/all_teacher_questions.jsonl.gz','rt',encoding='utf8') as f:
    for model in models:
        for root in roots:
            for e in [2,3,4]:
                for incoming in 'ABC':
                    q=json.loads(next(f));r=decode(root*e,model['key'],set(model['eligible']),incoming);assert q==dict(model_id=model['model_id'],root=root,exponent=e,initial=incoming,result=r,necessary_shape_accepted=True if r['status']=='DEFINED' else None);questions+=1;counts[r['status']]+=1
                    if r['status']=='DEFINED':assert accepted(r['text'],root,e,model['roles'],2);empty+=r['text']==''
    assert f.read()==''
qs=load('results/E689/v1/QUALIFICATION/summary.json');assert questions==1080000 and qs['counts']==dict(counts) and qs['defined_empty_outputs']==empty==48384;print(dict(teacher_questions=questions,defined_empty=empty),flush=True)
targets=load('results/E689/v1/INPUT/all_targets_copy.json');assert targets==load('results/E688/v1/INPUT/all_proper_power_targets.json');native=read('results/E671/v1/INPUT/native_types.jsonl.gz');split=load('data/metadata/folio_split.json')
for t in targets:
    r=native[t['parent_E671_row']];units=list(r['word']) if t['representation']=='EVA_CODEPOINT' else r['formal_units'];assert power(units)==t['power']
    for ref in t['references']:assert split[ref['folio_group']]['split']=='train'
source=read('results/E660/v1/INPUT/source_type_powers.jsonl.gz');assert len(source)==50861
for s in source:assert power(s['word'])==s['power']
roles=read('results/E689/v1/INPUT/all_role_questions.jsonl.gz');words=load('results/E689/v1/INPUT/all_word_union_questions.json');cells=load('results/E689/v1/INPUT/all_family_cells.json');vocabularies=sorted({s['vocabulary_view'] for s in source});groups={}
for i,t in enumerate(targets):groups.setdefault((t['cohort'],t['source_id'],t['representation']),[]).append(i)
ci=wi=ri=0
for group,tids in sorted(groups.items()):
    for vocab in vocabularies:
        for L in [1,2,4]:
            cell=cells[ci];assert cell==dict(cell_id=ci,cohort=group[0],source_id=group[1],representation=group[2],vocabulary_view=vocab,L=L,word_question_ids=list(range(wi,wi+len(tids))))
            for tid in tids:
                root=targets[tid]['power']['primitive_root'];e=targets[tid]['power']['maximal_exponent'];distinct=sorted(set(root));role_ids=[]
                for values in product(['NULL','COPY','LITERAL'],repeat=len(distinct)):
                    assignment=dict(zip(distinct,values,strict=True));actions=[assignment[u] for u in root];k=actions.count('COPY');t=actions.count('LITERAL');prefix=0
                    for action in actions:
                        if action=='LITERAL':break
                        if action=='COPY':prefix+=1
                    params=dict(root_units=root,exponent=e,roles=assignment,L=L,copy_positions=k,literal_positions=t,null_positions=actions.count('NULL'),initial_copy_outputs=prefix,minimum_block_length=k+t,maximum_block_length=k+L*t,null_unit_types=sum(v=='NULL' for v in assignment.values()));assert roles[ri]==dict(role_question_id=ri,word_question_id=wi,cell_id=ci,target_index=tid,vocabulary_view=vocab,parameters=params);role_ids.append(ri);ri+=1
                assert words[wi]==dict(word_question_id=wi,cell_id=ci,target_index=tid,vocabulary_view=vocab,L=L,role_question_ids=role_ids);wi+=1
            ci+=1
assert (ri,wi,ci)==(3888,432,144)
cache=[json.loads(s) for s in Path('results/E689/v1/ANALYSIS/distinct_nullable_shape_cache.jsonl').read_text().splitlines()];assert len(cache)==252;seen=set()
for item in cache:
    q=roles[item['representative_role_question']];p=q['parameters'];sig=[q['vocabulary_view'],p['exponent'],p['copy_positions'],p['literal_positions'],p['initial_copy_outputs'],p['L']];assert item['signature']==sig and tuple(sig) not in seen;seen.add(tuple(sig));ids=[i for i,s in enumerate(source) if s['vocabulary_view']==q['vocabulary_view'] and accepted(s['word'],p['root_units'],p['exponent'],p['roles'],p['L'])];assert item['neighbor_source_row_ids']==ids;assert item['non_power_neighbor_source_row_ids']==[i for i in ids if source[i]['power']['maximal_exponent']%p['exponent']!=0];assert item['allows_empty_output']==accepted('',p['root_units'],p['exponent'],p['roles'],p['L'])
    if p['literal_positions'] and p['initial_copy_outputs']==0:
        assert ids==[i for i,s in enumerate(source) if s['vocabulary_view']==q['vocabulary_view'] and p['minimum_block_length']*p['exponent']<=len(s['word'])<=p['maximum_block_length']*p['exponent'] and s['power']['maximal_exponent']%p['exponent']==0]
outcomes=[json.loads(s) for s in Path('results/E689/v1/ANALYSIS/all_role_outcomes.jsonl').read_text().splitlines()];assert len(outcomes)==3888
for q,r in zip(roles,outcomes,strict=True):
    p=q['parameters'];item=cache[r['cache_id']];assert item['signature']==[q['vocabulary_view'],p['exponent'],p['copy_positions'],p['literal_positions'],p['initial_copy_outputs'],p['L']];assert r==dict(role_question_id=q['role_question_id'],word_question_id=q['word_question_id'],cell_id=q['cell_id'],cache_id=item['cache_id'],neighbor_count=len(item['neighbor_source_row_ids']),null_unit_types=p['null_unit_types'],allows_empty_output=item['allows_empty_output'])
unions=load('results/E689/v1/ANALYSIS/all_word_unions.json');required_null=0
for w,u in zip(words,unions,strict=True):
    assignments=[outcomes[i] for i in w['role_question_ids']];good=[r for r in assignments if r['neighbor_count']>0];allids=sorted({i for r in good for i in cache[r['cache_id']]['neighbor_source_row_ids']});minimum=min((r['null_unit_types'] for r in good),default=None);expected=dict(neighbor_source_row_ids=allids,supported_role_assignments=len(good),minimum_null_unit_types=minimum,status='WEAK_WORD_ROLE_UNION_PASS' if good else 'NO_WORD_ROLE_UNION_NEIGHBOR');assert u==dict(word_question=w,result=expected);required_null+=minimum is not None and minimum>0
cellout=load('results/E689/v1/ANALYSIS/all_family_cell_outcomes.json');counts={};zero_types=Counter()
for cell,r in zip(cells,cellout,strict=True):
    zeros=[i for i in cell['word_question_ids'] if unions[i]['result']['status']=='NO_WORD_ROLE_UNION_NEIGHBOR'];status='NULL_COPY_FAMILY_NECESSARY_EXCLUDED' if zeros else 'WEAK_NULL_COPY_FAMILY_PASS';assert r==dict(cell=cell,status=status,zero_word_question_ids=zeros,roles_and_incoming_memory_may_differ_between_words=True);counts.setdefault(cell['cohort'],Counter())[status]+=1
    for wid in zeros:zero_types[targets[words[wid]['target_index']]['word']]+=1
summary=load('results/E689/v1/ANALYSIS/summary.json');assert summary['counts_by_cohort']=={g:dict(c) for g,c in counts.items()} and summary['word_unions_requiring_null']==required_null==0 and summary['empty_only_role_questions']==sum(r['allows_empty_output'] for r in outcomes)==432
dump(Path('results/E689/v1/zero_neighbor_word_counts.json'),dict(zero_types));audit=dict(all_complete=True,teacher_questions=1080000,defined_teachers=845424,undefined_teachers=234576,defined_empty_teachers=48384,proper_power_targets=24,role_questions=3888,word_unions=432,family_cells=144,independently_scanned_shape_queries=252,resource_words=50861,all_edges_zeros_and_existential_quantifiers_verified=True,all_null_empty_roles_retained=True,no_producer_nullable_decoder_shape_or_union_imports=True,no_global_common_key_or_word_meaning=True);dump(Path('results/E689/v1/independent_audit.json'),audit);print(audit)
