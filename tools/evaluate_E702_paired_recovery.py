from pathlib import Path
from collections import Counter
from fractions import Fraction
import sys,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.anchored_literal_prior import ProductCountPrior
from src.statistics.scaled_boundary_interval import ScaledBoundaryInterval,compare_intervals
from src.statistics.retained_recovery_diagnostics import classify_retained
for n in ['preregistration','code_freeze','books_freeze','input_freeze','prediction_freeze','evaluation_code_freeze']:verify_bindings(load('data/metadata/E702_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_retained_recovery_diagnostics.py');assert suite.countTestCases()==16 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();queries=read('results/E702/v1/INPUT/requests.jsonl.gz');truth={t['window_id']:t for t in read('results/E702/v1/INPUT/truth_only.jsonl.gz')};models=load('results/E700/v1/MODELS/frozen_models.json');base=ProductCountPrior(models['BASE_CONTINUOUS_M2']);space=ScaledBoundaryInterval(models['WORD_SPACE_M2']);phase=load('results/E702/v1/PREDICTIONS/phase_receipt.json');outcomes=[];candidate_rows=[];possible_rows=[]
frac=lambda r:Fraction(int(r['numerator']),int(r['denominator']))
for q in queries:
    qid=q['query_id'];meta={k:q[k] for k in ['query_id','window_id','window_start','model_name']}
    if qid in phase['unprocessed_query_ids']:outcomes.append(dict(**meta,status='UNPROCESSED_PHASE'));continue
    with gzip.open('results/E702/v1/PREDICTIONS/'+qid+'.json.gz','rt',encoding='utf8') as f:p=json.load(f)
    if 'result' not in p:outcomes.append(dict(**meta,status=p['status']));continue
    r=p['result'];t=truth[q['window_id']];text=t['projected_stream'];alphabet=q['search_request']['alphabet'];columns=r['observed_columns'];teacherkey=[alphabet.index(t['teacher_observed_key'][u]['text']) for u in columns];isbase=q['model_name']=='BASE_CONTINUOUS_M2';teacher_score=base.score(text) if isbase else space.bound(text,256);possible=sorted(r['best_retained_candidate_indices']) if isbase else sorted({i for c in r['possible_best_retained'] for i in c['candidate_indices']});relations=[];flags=[];rows=[]
    for c in r['retained_candidates']:
        if isbase:
            value=frac(c['exact_score']);relation='GT' if value>teacher_score else 'LT' if value<teacher_score else 'EQ'
        else:relation=compare_intervals(c['probability_interval'],teacher_score)
        same=c['key_indices']==teacherkey;assert same==(c['projected_text']==text);relations.append(relation);flags.append(same);correctmaps=sum(a==b for a,b in zip(c['key_indices'],teacherkey,strict=True));correctchars=sum(a==b for a,b in zip(c['projected_text'],text,strict=True));row=dict(query_id=qid,candidate_index=c['candidate_index'],restart=c['restart'],step=c['step'],relation_to_teacher=relation,teacher_observed_key=same,teacher_letterstream=same,correct_observed_mappings=correctmaps,observed_mappings=len(columns),correct_character_positions=correctchars,character_positions=len(text),possible_best_retained=c['candidate_index'] in possible);candidate_rows.append(row);rows.append(row)
        if row['possible_best_retained']:possible_rows.append(dict(**row,key_indices=c['key_indices'],projected_text=c['projected_text'],score_record=c.get('exact_score',c.get('probability_interval'))))
    diagnostic=classify_retained(relations,flags,possible);top=[rows[i] for i in possible];unique_keys={tuple(r['retained_candidates'][i]['key_indices']) for i in possible};outcomes.append(dict(**meta,status=r['status'],**diagnostic,teacher_score_kind='EXACT_FRACTION' if isbase else 'CONSERVATIVE_256BIT_INTERVAL',teacher_score=dict(numerator=str(teacher_score.numerator),denominator=str(teacher_score.denominator)) if isbase else teacher_score,teacher_key_indices=teacherkey,possible_best_retained_distinct_keys=len(unique_keys),possible_best_correct_observed_mappings_range=[min(c['correct_observed_mappings'] for c in top),max(c['correct_observed_mappings'] for c in top)],observed_mappings=len(columns),possible_best_correct_character_positions_range=[min(c['correct_character_positions'] for c in top),max(c['correct_character_positions'] for c in top)],character_positions=len(text),retained_candidates=len(rows),relations_to_teacher=dict(Counter(relations)),proposals=sum(run['proposals'] for run in r['runs']),oracle_supplied_key_entries=0,known_alphabet_models_and_encoding_family=True,no_word_division_or_meaning_claim=True))
summary=dict(queries=len(outcomes),status_counts=dict(Counter(r['status'] for r in outcomes)),diagnostic_categories_by_model={name:dict(Counter(r['diagnostic_category'] for r in outcomes if r.get('model_name')==name and 'diagnostic_category' in r)) for name in models},teacher_found_queries=sum(r.get('teacher_found_among_retained',False) for r in outcomes),all_possible_best_true_queries=sum(r.get('possible_best_retained_all_true',False) for r in outcomes),no_supplied_key_entries=True,no_global_optimum_or_native_claim=True,no_cross_model_raw_likelihood_comparison=True)
out=Path('results/E702/v1/EVALUATION');out.mkdir(parents=True,exist_ok=False);dump(out/'all_query_outcomes.json',outcomes);dump(out/'all_retained_candidate_evaluations.json',candidate_rows);dump(out/'all_possible_best_keys_and_strings.json',possible_rows);dump(out/'summary.json',summary);print(summary)
