from pathlib import Path
from collections import Counter
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E695_independent_literal_oracle import IndependentPrior
from src.statistics.exact_char_prior import read_fraction,fraction_record
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze','models_freeze','input_freeze','prediction_freeze','evaluation_code_freeze']:verify_bindings(load('data/metadata/E695_'+n+'.json')['bindings'])
queries=read('results/E695/v1/INPUT/requests.jsonl.gz');truth={t['query_id']:t for t in read('results/E695/v1/INPUT/truth_only.jsonl.gz')};priors={k:IndependentPrior(m) for k,m in load('results/E695/v1/MODELS/frozen_models.json').items()};phase=load('results/E695/v1/PREDICTIONS/phase_receipt.json');rows=[];winners=[]
for q in queries:
    qid=q['query_id'];t=truth[qid];meta={k:q[k] for k in ['query_id','window_start','withheld_K']}
    if qid in phase['unprocessed_query_ids']:
        for model in priors:rows.append(dict(**meta,model=model,status='UNPROCESSED_PHASE'))
        continue
    p=load('results/E695/v1/PREDICTIONS/'+qid+'/summary.json')
    if p['status'].startswith('NOT_'):
        for model in priors:rows.append(dict(**meta,model=model,status=p['status'],total_observed_maps=p.get('total_observed_maps'),maps_scored=0,global_preference_evaluated=False))
        continue
    values={name:dict(teacher_score=prior.score(t['projected_stream']),greater=0,equal=0,teacher_index=None,top_teacher=[],top_text=[],all_top=[]) for name,prior in priors.items()};seen=0;columns=sorted(q['solver_request']['domains'])
    for batch in p['batches']:
        for r in read(batch['path']):
            assert r['map_index']==seen;seen+=1;key_equal=r['assignment_indices']==t['teacher_assignment_indices'];text_equal=r['projected_text']==t['projected_stream'];assert key_equal==text_equal
            for name,v in values.items():
                score=read_fraction(r['scores'][name]);v['greater']+=int(score>v['teacher_score']);v['equal']+=int(score==v['teacher_score'])
                if key_equal:assert score==v['teacher_score'];v['teacher_index']=r['map_index']
                if r['map_index'] in p['models'][name]['top_map_indices']:
                    assert score==read_fraction(p['models'][name]['best_score']);v['all_top'].append(r['map_index'])
                    if key_equal:v['top_teacher'].append(r['map_index'])
                    if text_equal:v['top_text'].append(r['map_index'])
                    mapping={u:q['solver_request']['domains'][u][j] for u,j in zip(columns,r['assignment_indices'],strict=True)};winners.append(dict(query_id=qid,model=name,map_index=r['map_index'],observed_key=mapping,projected_text=r['projected_text'],teacher_observed_map=key_equal,teacher_letterstream=text_equal,score=r['scores'][name],global_optimum=p['status']=='COMPLETE'))
    assert seen==p['maps_scored']
    for name,v in values.items():
        complete=p['status']=='COMPLETE';assert v['all_top']==p['models'][name]['top_map_indices'];assert not complete or v['teacher_index'] is not None
        rows.append(dict(**meta,model=name,status=p['status'],total_observed_maps=p['total_observed_maps'],maps_scored=seen,teacher_score=fraction_record(v['teacher_score']),teacher_map_found_index=v['teacher_index'],maps_with_greater_teacher_score=v['greater'],maps_with_equal_teacher_score=v['equal'],teacher_rank_interval=[v['greater']+1,v['greater']+v['equal']] if complete else None,teacher_is_top=complete and bool(v['top_teacher']),unique_true_key_preference=complete and len(v['all_top'])==1 and bool(v['top_teacher']),unique_true_letterstream_preference=complete and len(v['all_top'])==len(v['top_text']) and bool(v['top_text']),top_map_indices=v['all_top'],top_teacher_indices=v['top_teacher'],top_wrong_maps=len(v['all_top'])-len(v['top_teacher']),known_observed_literal_symbols=len(t['known_observed_literal_symbols']),withheld_observed_symbols=len(t['unknown_observed_symbols']),observed_symbols=t['observed_symbols'],design_alphabet=t['full_design_alphabet'],source_characters=t['source_characters'],oracle_supplied_anchors=True,K0_is_roundtrip=q['withheld_K']==0,no_dictionary_or_word_boundary_claim=True,global_preference_evaluated=complete))
summary=dict(model_questions=len(rows),status_counts=dict(Counter(r['status'] for r in rows)),unique_true_preferences_by_model={name:sum(r.get('unique_true_key_preference',False) for r in rows if r['model']==name) for name in priors},unique_true_withheld_preferences_by_model={name:sum(r.get('unique_true_key_preference',False) and r['withheld_K']!=0 for r in rows if r['model']==name) for name in priors},wrong_top_maps_by_model={name:sum(r.get('top_wrong_maps',0) for r in rows if r['model']==name) for name in priors},all_teacher_strings_legal_without_dictionary=True,posterior_confidence_not_calibrated=True,no_native_or_authentic_key_recovery=True)
out=Path('results/E695/v1/EVALUATION');out.mkdir(parents=True,exist_ok=False);dump(out/'all_model_outcomes.json',rows);dump(out/'all_top_map_and_string_classes.json',winners);dump(out/'summary.json',summary);print(summary)
