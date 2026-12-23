from pathlib import Path
from collections import defaultdict
import sys,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.boundary_recovery_metrics import cut_metrics,boundary_scores
from src.statistics.anchored_literal_prior import ProductCountPrior
from src.statistics.exact_char_prior import read_fraction,fraction_record
for n in ['preregistration','code_freeze','input_freeze','prediction_freeze','evaluation_code_freeze']:verify_bindings(load('data/metadata/E704_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_boundary_recovery_metrics.py');assert suite.countTestCases()==18 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();queries=read('results/E704/v1/INPUT/letterstream_requests.jsonl.gz');truth={r['window_id']:r for r in read('results/E704/v1/INPUT/reference_cuts_only.jsonl.gz')};prior=ProductCountPrior(load('results/E700/v1/MODELS/frozen_models.json')['WORD_SPACE_M2']);phase=load('results/E704/v1/PREDICTIONS/phase_receipt.json');rows=[];witnesses=[];teacher=[]
for q in queries:
    wid=q['window_id']
    if wid in phase['unprocessed_window_ids']:teacher.append(dict(window_id=wid,status='UNPROCESSED_PHASE'));continue
    with gzip.open('results/E704/v1/PREDICTIONS/'+wid+'.json.gz','rt',encoding='utf8') as f:p=json.load(f)
    if p['status']!='COMPLETE':teacher.append(dict(window_id=wid,status=p['status']));continue
    t=truth[wid];n=len(q['oracle_letterstream']);reference=t['reference_cuts'];score=prior.score(' '.join(t['original_words']));best=read_fraction(p['reader_result']['maximum_rendering_probability']);assert score<=best;teacher.append(dict(window_id=wid,status='COMPLETE',letters=n,reference_words=len(t['original_words']),reference_internal_boundaries=len(reference)-1,teacher_spaced_string_probability=fraction_record(score),model_maximum_rendering_probability=p['reader_result']['maximum_rendering_probability'],teacher_is_one_global_best_rendering=score==best,all_best_renderings=p['reader_result']['best_rendering_count'],source_cut_list_matches_primary=reference==p['primary_M2_cuts'],oracle_letters_supplied=True,reference_WORD_convention_not_linguistic_certification=True))
    methods=dict(M2_VITERBI_FIRST=p['primary_M2_cuts'],FIXED_TRAIN_MEAN_PERIOD=p['FIXED_TRAIN_MEAN_PERIOD_cuts'],NO_INTERNAL_GAPS=p['NO_INTERNAL_GAPS_cuts'])
    for name,cuts in methods.items():rows.append(dict(window_id=wid,method=name,cuts=cuts,**cut_metrics(cuts,reference,n)))
    for i,cuts in enumerate(p['reader_result']['best_cut_witnesses']):witnesses.append(dict(window_id=wid,witness_index=i,primary=i==0,scope='ONLY_STORED_WITNESS_NOT_WHOLE_TIE_SET',cuts=cuts,**cut_metrics(cuts,reference,n)))
aggregates=[]
for method in ['M2_VITERBI_FIRST','FIXED_TRAIN_MEAN_PERIOD','NO_INTERNAL_GAPS']:
    group=[r for r in rows if r['method']==method];tp=sum(r['boundary_true_positives'] for r in group);fp=sum(r['boundary_false_positives'] for r in group);fn=sum(r['boundary_false_negatives'] for r in group);aggregates.append(dict(method=method,windows=len(group),**boundary_scores(tp,fp,fn),matching_token_spans=sum(r['matching_token_spans'] for r in group),predicted_tokens=sum(r['predicted_tokens'] for r in group),reference_tokens=sum(r['reference_tokens'] for r in group),exact_windows=sum(r['exact_cut_list_match'] for r in group)))
out=Path('results/E704/v1/EVALUATION');out.mkdir(parents=True,exist_ok=False);dump(out/'per_window_method_metrics.json',rows);dump(out/'stored_witness_metrics.json',witnesses);dump(out/'teacher_rendering_comparisons.json',teacher);dump(out/'micro_aggregates.json',aggregates);dump(out/'summary.json',dict(oracle_letters_supplied=True,windows=len(queries),processed_windows=sum(t['status']=='COMPLETE' for t in teacher),teacher_global_best_windows=sum(t.get('teacher_is_one_global_best_rendering',False) for t in teacher),exact_primary_word_division_windows=sum(r['exact_cut_list_match'] for r in rows if r['method']=='M2_VITERBI_FIRST'),primary_method='M2_VITERBI_FIRST',reference_cuts_hidden_until_frozen_predictions=True,no_keyrecovery_or_native_claim=True));print(load(out/'summary.json'));print(aggregates)
