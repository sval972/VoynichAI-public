from pathlib import Path
from itertools import product
from collections import Counter
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.E688_independent_shape import accepted
from tools.E687_independent_copy import decode
from tools.E660_independent_powers import power
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in Path('data/metadata').glob('E688*.json'):
    d=load(p)
    if 'bindings' in d:verify_bindings(d['bindings'])
for tag in ['E688_CARRY_COPY_TEACHER_QUALIFICATION','E688_ALL_NATIVE_CARRY_SHAPE_QUESTIONS','E688_CARRY_COPY_REPEATED_TYPE_COVERAGE']:check_guard(tag)
models=load('results/E687/v1/QUALIFICATION/models.json');roots=[''.join(x) for n in range(1,6) for x in product('ab',repeat=n)];counts=Counter();questions=0
with gzip.open('results/E688/v1/QUALIFICATION/all_teacher_questions.jsonl.gz','rt',encoding='utf8') as f:
    for model in models:
        ops=[u for u,v in model['key'].items() if v is None];op=ops[0] if ops else None
        for root in roots:
            for e in [2,3,4]:
                for initial in 'ABC':
                    q=json.loads(next(f));r=decode(root*e,model['key'],set(model['eligible']),initial);assert q==dict(model_id=model['model_id'],root=root,exponent=e,initial=initial,result=r,necessary_shape_accepted=True if r['status']=='DEFINED' else None);counts[r['status']]+=1;questions+=1
                    if r['status']=='DEFINED':assert accepted(r['text'],root,e,op,2)
    assert f.read()==''
assert questions==749952 and dict(counts)==load('results/E688/v1/QUALIFICATION/summary.json')['counts'];print(dict(qualification_questions=questions,counts=dict(counts)),flush=True)
native=read('results/E671/v1/INPUT/native_types.jsonl.gz');inventories=load('results/E687/v1/NATIVE/initial_unit_inventories.json');qs=read('results/E688/v1/INPUT/all_native_shape_questions.jsonl.gz');cells=load('results/E688/v1/INPUT/all_operator_cells.json');targets=load('results/E688/v1/INPUT/all_proper_power_targets.json');expected_targets=[];by_group={};split=load('data/metadata/folio_split.json')
for i,r in enumerate(native):
    for rep in ['EVA_CODEPOINT','STA_FORMAL']:
        units=list(r['word']) if rep=='EVA_CODEPOINT' else r['formal_units'];p=power(units);assert p==r[rep+'_power']
        if p['maximal_exponent']>1:
            t=dict(parent_E671_row=i,E670_type_index=r['E670_type_index'],word=r['word'],cohort=r['cohort'],source_id=r['source_id'],representation=rep,power=p,occurrences=r['occurrences'],references=r['references']);expected_targets.append(t);by_group.setdefault((r['cohort'],r['source_id'],rep),[]).append(t)
            for ref in r['references']:assert split[ref['folio_group']]['split']=='train'
assert targets==expected_targets and len(targets)==24
source=read('results/E660/v1/INPUT/source_type_powers.jsonl.gz');assert len(source)==50861
for r in source:assert r['power']==power(r['word'])
vocabs=sorted({r['vocabulary_view'] for r in source});ci=qi=0
for inventory in inventories:
    group=tuple(inventory[x] for x in ['cohort','source_id','representation']);members=by_group[group]
    for op in [None]+[r['unit'] for r in inventory['inventory']['units']]:
        for vocab in vocabs:
            for L in [1,2,4]:
                cell=cells[ci];assert cell==dict(cell_id=ci,cohort=group[0],source_id=group[1],representation=group[2],operator=op,vocabulary_view=vocab,L=L,question_ids=list(range(qi,qi+len(members))))
                for t in members:
                    q=qs[qi];root=t['power']['primitive_root'];e=t['power']['maximal_exponent'];n=len(root);k=sum(u==op for u in root) if op is not None else 0;r=0
                    if op is not None:
                        while r<n and root[r]==op:r+=1
                    params=dict(root_units=root,exponent=e,operator=op,L=L,root_length=n,copy_units_per_root=k,initial_copy_run=r,minimum_block_length=n,maximum_block_length=(n-k)*L+k,all_copy=k==n);assert q==dict(question_id=qi,cell_id=ci,target=t,vocabulary_view=vocab,parameters=params);qi+=1
                ci+=1
assert ci==len(cells)==4032 and qi==len(qs)==12096
cache=[json.loads(s) for s in Path('results/E688/v1/ANALYSIS/distinct_shape_neighbor_cache.jsonl').read_text().splitlines()];assert len(cache)==108;seen=set()
for item in cache:
    q=qs[item['representative_question']];p=q['parameters'];sig=[q['vocabulary_view'],p['exponent'],p['root_length'],p['copy_units_per_root'],p['initial_copy_run'],p['L'],p['all_copy']];assert item['signature']==sig and tuple(sig) not in seen;seen.add(tuple(sig));root=p['root_units'];e=p['exponent'];op=p['operator'];L=p['L'];eligible=[i for i,s in enumerate(source) if s['vocabulary_view']==q['vocabulary_view'] and accepted(s['word'],root,e,op,L)];nonpower=[i for i in eligible if source[i]['power']['maximal_exponent']%e!=0];assert item['neighbor_source_row_ids']==eligible and item['non_power_neighbor_source_row_ids']==nonpower
    if p['initial_copy_run']==0:
        baseline=[i for i,s in enumerate(source) if s['vocabulary_view']==q['vocabulary_view'] and p['minimum_block_length']*e<=len(s['word'])<=p['maximum_block_length']*e and s['power']['maximal_exponent']%e==0];assert baseline==eligible
outcomes=[json.loads(s) for s in Path('results/E688/v1/ANALYSIS/all_question_outcomes.jsonl').read_text().splitlines()];assert len(outcomes)==12096
for q,r in zip(qs,outcomes,strict=True):
    p=q['parameters'];item=cache[r['cache_id']];assert item['signature']==[q['vocabulary_view'],p['exponent'],p['root_length'],p['copy_units_per_root'],p['initial_copy_run'],p['L'],p['all_copy']];assert r==dict(question_id=q['question_id'],cell_id=q['cell_id'],cache_id=item['cache_id'],neighbor_count=len(item['neighbor_source_row_ids']),non_power_neighbor_count=len(item['non_power_neighbor_source_row_ids']),status='NO_SHAPE_NEIGHBOR' if not item['neighbor_source_row_ids'] else 'WEAK_SHAPE_SUPPORTED')
cellresults=load('results/E688/v1/ANALYSIS/all_operator_cell_outcomes.json');aggregate={};nonpowercells=0;unsupported=Counter();operator_survivors=[]
for cell,r in zip(cells,cellresults,strict=True):
    rs=[outcomes[i] for i in cell['question_ids']];zeros=[x['question_id'] for x in rs if x['neighbor_count']==0];status='REPEATED_TYPE_COVERAGE_EXCLUDED' if zeros else 'WEAK_REPEATED_TYPE_PASS';nonpower=any(x['non_power_neighbor_count']>0 for x in rs);assert r==dict(cell=cell,status=status,zero_neighbor_question_ids=zeros,unprocessed_question_ids=[],any_non_power_neighbor=nonpower);aggregate.setdefault(cell['cohort'],Counter())[status]+=1;nonpowercells+=nonpower
    for qid in zeros:unsupported[qs[qid]['target']['word']]+=1
    if status=='WEAK_REPEATED_TYPE_PASS' and nonpower:operator_survivors.append(dict(cell=cell,source_word_matches_are_not_translations=True))
summary=load('results/E688/v1/ANALYSIS/summary.json');assert summary['counts_by_cohort']=={k:dict(v) for k,v in aggregate.items()} and summary['cells_with_non_power_neighbors']==nonpowercells==60 and summary['status']=='COMPLETE'
dump(Path('results/E688/v1/weak_cells_with_non_power_neighbors.json'),operator_survivors);dump(Path('results/E688/v1/zero_neighbor_type_counts.json'),dict(unsupported));audit=dict(all_complete=True,qualification_questions=749952,defined=counts['DEFINED'],undefined=counts['UNDEFINED_COPY_CONTEXT'],proper_power_native_rows=24,native_questions=12096,operator_cells=4032,all_108_cache_languages_independently_enumerated=True,source_resource_words=50861,all_shape_edges_and_zero_certificates_checked=True,baseline_power_parity_checked=True,non_power_neighbor_cells=60,no_producer_shape_or_decoder_imports=True,no_global_common_key_or_predecessor_claim=True);dump(Path('results/E688/v1/independent_audit.json'),audit);print(audit)
