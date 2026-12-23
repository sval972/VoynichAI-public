from pathlib import Path
from collections import defaultdict,Counter
import sys,json,time
sys.path.insert(0,str(Path.cwd()))
from src.statistics.carry_copy_shapes import accepts_shape,shape_signature
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','native_code_freeze','native_input_freeze']:verify_bindings(load('data/metadata/E688_'+n+'.json')['bindings'])
cfg=load('data/metadata/E688_preregistration.json');questions=read('results/E688/v1/INPUT/all_native_shape_questions.jsonl.gz');cells=load('results/E688/v1/INPUT/all_operator_cells.json');source=read('results/E660/v1/INPUT/source_type_powers.jsonl.gz');by_len=defaultdict(list)
for i,r in enumerate(source):by_len[r['vocabulary_view'],len(r['word'])].append(i)
out=Path('results/E688/v1/ANALYSIS');out.mkdir(exist_ok=False);cache={};outcomes={};start=time.monotonic();stop=None
with (out/'distinct_shape_neighbor_cache.jsonl').open('x',encoding='utf8',newline='\n') as ch,(out/'all_question_outcomes.jsonl').open('x',encoding='utf8',newline='\n') as qh:
    for q in questions:
        if Path(cfg['stop_marker']).exists():stop='STOP_MARKER';break
        if time.monotonic()-start>=cfg['phase_seconds']:stop='TIME_LIMIT';break
        p=q['parameters'];vocab=q['vocabulary_view'];signature=(vocab,)+shape_signature(p)
        if signature not in cache:
            eligible=[]
            for d in range(p['minimum_block_length'],p['maximum_block_length']+1):
                eligible.extend(i for i in by_len[vocab,p['exponent']*d] if accepts_shape(source[i]['word'],p))
            eligible.sort();nonpower=[i for i in eligible if source[i]['power']['maximal_exponent']%p['exponent']!=0];item=dict(cache_id=len(cache),signature=list(signature),representative_question=q['question_id'],neighbor_source_row_ids=eligible,non_power_neighbor_source_row_ids=nonpower);cache[signature]=item;ch.write(json.dumps(item,separators=(',',':'))+'\n');ch.flush()
        item=cache[signature];record=dict(question_id=q['question_id'],cell_id=q['cell_id'],cache_id=item['cache_id'],neighbor_count=len(item['neighbor_source_row_ids']),non_power_neighbor_count=len(item['non_power_neighbor_source_row_ids']),status='NO_SHAPE_NEIGHBOR' if not item['neighbor_source_row_ids'] else 'WEAK_SHAPE_SUPPORTED');outcomes[q['question_id']]=record;qh.write(json.dumps(record,separators=(',',':'))+'\n');qh.flush()
        if ch.tell()+qh.tell()>cfg['max_artifact_bytes']:stop='ARTIFACT_LIMIT';break
    results=[];counts=defaultdict(Counter)
    for cell in cells:
        known=[outcomes.get(i) for i in cell['question_ids']];zeros=[r['question_id'] for r in known if r is not None and r['neighbor_count']==0]
        status='REPEATED_TYPE_COVERAGE_EXCLUDED' if zeros else ('WEAK_REPEATED_TYPE_PASS' if all(r is not None for r in known) else 'CENSORED')
        result=dict(cell=cell,status=status,zero_neighbor_question_ids=zeros,unprocessed_question_ids=[i for i,r in zip(cell['question_ids'],known,strict=True) if r is None],any_non_power_neighbor=any(r is not None and r['non_power_neighbor_count']>0 for r in known));results.append(result);counts[cell['cohort']][status]+=1
dump(out/'all_operator_cell_outcomes.json',results);dump(out/'summary.json',dict(status='COMPLETE' if stop is None else 'CENSORED',stop_reason=stop,completed_questions=len(outcomes),total_questions=len(questions),distinct_cached_shapes=len(cache),operator_cells=len(cells),counts_by_cohort={k:dict(v) for k,v in counts.items()},cells_with_non_power_neighbors=sum(r['any_non_power_neighbor'] for r in results),seconds=time.monotonic()-start,all_operator_candidates_retained=True,no_global_shared_key_or_predecessor_consistency_checked=True));print(load(out/'summary.json'))
