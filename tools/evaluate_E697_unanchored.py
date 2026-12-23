from pathlib import Path
from collections import Counter
from fractions import Fraction
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E695_independent_literal_oracle import IndependentPrior
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','books_freeze','input_freeze','prediction_freeze','evaluation_code_freeze']:verify_bindings(load('data/metadata/E697_'+n+'.json')['bindings'])
cfg=load('data/metadata/E697_preregistration.json');model=load('results/E695/v1/MODELS/frozen_models.json')['M2'];prior=IndependentPrior(model);queries=read('results/E697/v1/INPUT/requests.jsonl.gz');truth={t['query_id']:t for t in read('results/E697/v1/INPUT/truth_only.jsonl.gz')};phase=load('results/E697/v1/PREDICTIONS/phase_receipt.json');outcomes=[];bestrows=[];candidates=[]
frac=lambda r:Fraction(int(r['numerator']),int(r['denominator']))
for q in queries:
    qid=q['query_id'];t=truth[qid];meta={k:q[k] for k in ['query_id','window_start','word_count']}
    if qid in phase['unprocessed_query_ids']:outcomes.append(dict(**meta,status='UNPROCESSED_PHASE'));continue
    with gzip.open('results/E697/v1/PREDICTIONS/'+qid+'.json.gz','rt',encoding='utf8') as f:record=json.load(f)
    if 'result' not in record:outcomes.append(dict(**meta,status=record['status']));continue
    r=record['result'];teachertext=t['projected_stream'];teacherscore=prior.score(teachertext);columns=r['observed_columns'];alphabet=q['search_request']['alphabet'];teacherkey=[alphabet.index(t['teacher_observed_key'][u]['text']) for u in columns];teacherfound=False;rows=[]
    for c in r['retained_candidates']:
        key_equal=c['key_indices']==teacherkey;text_equal=c['projected_text']==teachertext;assert key_equal==text_equal;teacherfound|=key_equal;value=frac(c['exact_score']);assert value==prior.score(c['projected_text']);correctmaps=sum(a==b for a,b in zip(c['key_indices'],teacherkey,strict=True));correctchars=sum(a==b for a,b in zip(c['projected_text'],teachertext,strict=True));row=dict(query_id=qid,candidate_index=c['candidate_index'],restart=c['restart'],step=c['step'],teacher_key=key_equal,teacher_letterstream=text_equal,correct_observed_mappings=correctmaps,observed_mappings=len(columns),correct_character_positions=correctchars,character_positions=len(teachertext),score_vs_teacher=(value>teacherscore)-(value<teacherscore),best_retained=c['candidate_index'] in r['best_retained_candidate_indices']);candidates.append(row)
        if row['best_retained']:rows.append(row);bestrows.append(dict(**row,projected_text=c['projected_text'],key_indices=c['key_indices'],exact_score=c['exact_score']))
    best=frac(r['best_retained_exact_score']);comparison=(best>teacherscore)-(best<teacherscore);alltrue=all(x['teacher_letterstream'] for x in rows)
    if alltrue:category='TRUE_BEST_RETAINED'
    elif comparison>0:category='PRIOR_MISSELECTS_WITNESS'
    elif comparison==0:category='PRIOR_TIE_WITNESS'
    else:category='SEARCH_INSUFFICIENT'
    outcomes.append(dict(**meta,status=r['status'],diagnostic_category=category,teacher_found_among_retained=teacherfound,all_best_retained_texts_true=alltrue,teacher_exact_score=dict(numerator=str(teacherscore.numerator),denominator=str(teacherscore.denominator)),best_retained_exact_score=r['best_retained_exact_score'],best_vs_teacher=comparison,best_retained_distinct_observed_keys=len(r['best_retained_distinct_key_indices']),best_retained_distinct_strings=len(r['best_retained_distinct_strings']),best_correct_observed_mappings_range=[min(x['correct_observed_mappings'] for x in rows),max(x['correct_observed_mappings'] for x in rows)],observed_mappings=len(columns),best_correct_character_positions_range=[min(x['correct_character_positions'] for x in rows),max(x['correct_character_positions'] for x in rows)],character_positions=len(teachertext),retained_candidates=len(r['retained_candidates']),proposals=sum(run['proposals'] for run in r['runs']),maximum_recenter_drift=r['maximum_recenter_drift'],oracle_key_anchors=0,alphabet_and_model_supplied=True,no_global_optimum_or_uniqueness_claim=True,no_word_division_or_meaning_claim=True))
out=Path('results/E697/v1/EVALUATION');out.mkdir(parents=True,exist_ok=False);dump(out/'all_query_outcomes.json',outcomes);dump(out/'all_retained_candidate_evaluations.json',candidates);dump(out/'all_best_retained_keys_and_texts.json',bestrows);dump(out/'summary.json',dict(queries=len(outcomes),status_counts=dict(Counter(r['status'] for r in outcomes)),diagnostic_categories=dict(Counter(r['diagnostic_category'] for r in outcomes if 'diagnostic_category' in r)),teacher_found_queries=sum(r.get('teacher_found_among_retained',False) for r in outcomes),all_best_retained_true_queries=sum(r.get('all_best_retained_texts_true',False) for r in outcomes),no_supplied_key_mappings=True,no_native_or_authentic_recovery=True,no_global_optimum_claim=True));print(load(out/'summary.json'))
