from pathlib import Path
from collections import defaultdict,Counter
import sys,time,json
sys.path.insert(0,str(Path.cwd()))
from src.statistics.nullable_copy_shapes import nullable_accepts,nullable_signature,role_union
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','native_code_freeze','native_input_freeze']:verify_bindings(load('data/metadata/E689_'+n+'.json')['bindings'])
cfg=load('data/metadata/E689_preregistration.json');questions=read('results/E689/v1/INPUT/all_role_questions.jsonl.gz');words=load('results/E689/v1/INPUT/all_word_union_questions.json');cells=load('results/E689/v1/INPUT/all_family_cells.json');source=read('results/E660/v1/INPUT/source_type_powers.jsonl.gz');bylen=defaultdict(list)
for i,r in enumerate(source):bylen[r['vocabulary_view'],len(r['word'])].append(i)
out=Path('results/E689/v1/ANALYSIS');out.mkdir(exist_ok=False);cache={};results={};start=time.monotonic();stop=None
with (out/'distinct_nullable_shape_cache.jsonl').open('x',encoding='utf8',newline='\n') as ch,(out/'all_role_outcomes.jsonl').open('x',encoding='utf8',newline='\n') as rh:
    for q in questions:
        if Path(cfg['stop_marker']).exists():stop='STOP_MARKER';break
        if time.monotonic()-start>=cfg['phase_seconds']:stop='TIME_LIMIT';break
        p=q['parameters'];vocab=q['vocabulary_view'];signature=(vocab,)+nullable_signature(p)
        if signature not in cache:
            ids=[]
            for d in range(p['minimum_block_length'],p['maximum_block_length']+1):
                ids.extend(i for i in bylen[vocab,p['exponent']*d] if nullable_accepts(source[i]['word'],p))
            ids.sort();record=dict(cache_id=len(cache),signature=list(signature),representative_role_question=q['role_question_id'],neighbor_source_row_ids=ids,allows_empty_output=nullable_accepts('',p),non_power_neighbor_source_row_ids=[i for i in ids if source[i]['power']['maximal_exponent']%p['exponent']!=0]);cache[signature]=record;ch.write(json.dumps(record,separators=(',',':'))+'\n');ch.flush()
        record=cache[signature];r=dict(role_question_id=q['role_question_id'],word_question_id=q['word_question_id'],cell_id=q['cell_id'],cache_id=record['cache_id'],neighbor_count=len(record['neighbor_source_row_ids']),null_unit_types=p['null_unit_types'],allows_empty_output=record['allows_empty_output']);results[q['role_question_id']]=r;rh.write(json.dumps(r,separators=(',',':'))+'\n');rh.flush()
        if rh.tell()+ch.tell()>cfg['max_artifact_bytes']:stop='ARTIFACT_LIMIT';break
    byid={r['cache_id']:r for r in cache.values()};unions=[]
    for w in words:
        if not all(i in results for i in w['role_question_ids']):u=dict(status='CENSORED',neighbor_source_row_ids=[],supported_role_assignments=None,minimum_null_unit_types=None)
        else:u=role_union([dict(neighbor_source_row_ids=byid[results[i]['cache_id']]['neighbor_source_row_ids'],null_unit_types=results[i]['null_unit_types']) for i in w['role_question_ids']])
        unions.append(dict(word_question=w,result=u))
    cellresults=[];counts=defaultdict(Counter)
    for cell in cells:
        rs=[unions[i]['result'] for i in cell['word_question_ids']];zeros=[i for i,r in zip(cell['word_question_ids'],rs,strict=True) if r['status']=='NO_WORD_ROLE_UNION_NEIGHBOR'];censored=any(r['status']=='CENSORED' for r in rs);status='CENSORED' if censored else ('NULL_COPY_FAMILY_NECESSARY_EXCLUDED' if zeros else 'WEAK_NULL_COPY_FAMILY_PASS');counts[cell['cohort']][status]+=1;cellresults.append(dict(cell=cell,status=status,zero_word_question_ids=zeros,roles_and_incoming_memory_may_differ_between_words=True))
dump(out/'all_word_unions.json',unions);dump(out/'all_family_cell_outcomes.json',cellresults);dump(out/'summary.json',dict(status='COMPLETE' if stop is None else 'CENSORED',stop_reason=stop,completed_role_questions=len(results),total_role_questions=len(questions),word_union_questions=len(words),family_cells=len(cells),distinct_cached_shapes=len(cache),counts_by_cohort={k:dict(v) for k,v in counts.items()},word_unions_requiring_null=sum(r['result']['minimum_null_unit_types'] is not None and r['result']['minimum_null_unit_types']>0 for r in unions),empty_only_role_questions=sum(r['allows_empty_output'] for r in results.values()),seconds=time.monotonic()-start,no_global_common_role_key_or_predecessor_consistency=True));print(load(out/'summary.json'))
