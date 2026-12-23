from pathlib import Path
from collections import Counter
from fractions import Fraction
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.scaled_boundary_interval import compare_intervals
for n in ['preregistration','transfer_code_freeze','models_freeze','input_freeze','prediction_freeze','evaluation_code_freeze']:verify_bindings(load('data/metadata/E700_'+n+'.json')['bindings'])
queries=read('results/E700/v1/INPUT/candidate_text_requests.jsonl.gz');truth={r['query_id']:r for r in read('results/E700/v1/INPUT/truth_only_keys_and_source.jsonl.gz')};phase=load('results/E700/v1/PREDICTIONS/phase_receipt.json');rows=[];witnesses=[]
frac=lambda r:Fraction(int(r['numerator']),int(r['denominator']))
for q in queries:
    qid=q['query_id'];meta={k:q[k] for k in ['query_id','window_start','word_count']}
    if qid in phase['unprocessed_query_ids']:rows.append(dict(**meta,status='UNPROCESSED_PHASE'));continue
    with gzip.open('results/E700/v1/PREDICTIONS/'+qid+'.json.gz','rt',encoding='utf8') as f:p=json.load(f)
    if p['status']!='COMPLETE':rows.append(dict(**meta,status=p['status']));continue
    t=truth[qid];teacher_id=t['teacher_candidate_id'];scores={r['candidate_id']:r for r in p['candidate_scores']};teacher=scores[teacher_id];keys={r['candidate_id']:r['key_indices'] for r in t['candidate_keys']};texts={r['candidate_id']:r['letterstream'] for r in q['candidates']};base_teacher=frac(teacher['BASE_CONTINUOUS_M2_probability']);groups={name:dict(GT=[],LT=[],EQ=[],UNRESOLVED_OVERLAP=[]) for name in ['BASE_CONTINUOUS_M2','WORD_SPACE_M2']}
    for cid,s in scores.items():
        if cid==teacher_id:continue
        value=frac(s['BASE_CONTINUOUS_M2_probability']);groups['BASE_CONTINUOUS_M2']['GT' if value>base_teacher else 'LT' if value<base_teacher else 'EQ'].append(cid);cert=compare_intervals(s['WORD_SPACE_M2_interval'],teacher['WORD_SPACE_M2_interval']);groups['WORD_SPACE_M2'][cert].append(cid)
    for model,g in groups.items():
        count=sum(map(len,g.values()));assert count==t['neighbor_count'];rows.append(dict(**meta,model=model,status='COMPLETE',teacher_candidate_id=teacher_id,neighbors=count,strictly_better_neighbor_ids=g['GT'],strictly_worse_neighbor_ids=g['LT'],exact_equal_neighbor_ids=g['EQ'],unresolved_overlap_neighbor_ids=g['UNRESOLVED_OVERLAP'],strictly_better=len(g['GT']),strictly_worse=len(g['LT']),exact_equal=len(g['EQ']),unresolved_overlap=len(g['UNRESOLVED_OVERLAP']),teacher_strict_local_maximum=len(g['LT'])==count,teacher_not_global_maximum_proved=bool(g['GT']),observed_mappings=t['observed_symbols'],source_characters=t['source_characters'],oracle_teacher_neighborhood_not_keyrecovery=True,no_global_recovery_or_language_claim=True))
        for category in ['GT','EQ','UNRESOLVED_OVERLAP']:
            for cid in g[category]:witnesses.append(dict(query_id=qid,model=model,candidate_id=cid,relation_to_teacher=category,key_indices=keys[cid],letterstream=texts[cid],score_record=scores[cid]))
summary=dict(model_questions=sum('model' in r for r in rows),window_conditions=len(queries),status_counts=dict(Counter(r['status'] for r in rows)),by_model={name:dict(strictly_better_neighbor_witnesses=sum(r['strictly_better'] for r in rows if r.get('model')==name),exact_equal_neighbors=sum(r['exact_equal'] for r in rows if r.get('model')==name),unresolved_overlaps=sum(r['unresolved_overlap'] for r in rows if r.get('model')==name),strict_local_maximum_conditions=sum(r['teacher_strict_local_maximum'] for r in rows if r.get('model')==name),teacher_not_global_maximum_conditions=sum(r['teacher_not_global_maximum_proved'] for r in rows if r.get('model')==name)) for name in ['BASE_CONTINUOUS_M2','WORD_SPACE_M2']},oracle_diagnostic_not_keyrecovery=True,no_raw_cross_model_likelihood_comparison=True,no_native_or_global_optimum_claim=True)
out=Path('results/E700/v1/EVALUATION');out.mkdir(parents=True,exist_ok=False);dump(out/'all_model_window_outcomes.json',rows);dump(out/'all_better_equal_or_unresolved_witnesses.json',witnesses);dump(out/'summary.json',summary);print(summary)
