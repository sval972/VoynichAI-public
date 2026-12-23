from pathlib import Path
from collections import Counter
from fractions import Fraction
import sys,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.forecast_recovery_metrics import measure_forecast
from src.statistics.exact_char_prior import fraction_record
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze','keysets_freeze','input_freeze','prediction_freeze','evaluation_code_freeze']:verify_bindings(load('data/metadata/E705_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_forecast_recovery_metrics.py');assert suite.countTestCases()==20 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();queries=read('results/E705/v1/INPUT/forecast_requests.jsonl.gz');truth={t['future_window_id']:t for t in read('results/E705/v1/INPUT/future_truth_only.jsonl.gz')};phase=load('results/E705/v1/PREDICTIONS/phase_receipt.json');rows=[];errors=[];origins={}
for wid,t in truth.items():
    positions=[]
    for wi,(w,r) in enumerate(zip(t['original_words'],t['source_records'],strict=True)):
        offset=r['projection']['source_start_byte']
        for ci,char in enumerate(w):
            end=offset+len(char.encode('utf8'));positions.append(dict(source_word_index=wi,source_character_index_in_word=ci,source_span_index=r['source_span_index'],source_start_byte=offset,source_end_byte=end));offset=end
        assert offset==r['projection']['source_end_byte']
    assert len(positions)==len(t['projected_stream']);origins[wid]=positions
for q in queries:
    meta={k:q[k] for k in ['query_id','future_window_id','future_start','keyset_id','discovery_window_id','discovery_start','model_name','mode']};qid=q['query_id']
    if qid in phase['unprocessed_query_ids']:rows.append(dict(**meta,status='UNPROCESSED_PHASE'));continue
    with gzip.open('results/E705/v1/PREDICTIONS/'+qid+'.json.gz','rt',encoding='utf8') as f:p=json.load(f)
    if p['status']!='COMPLETE':rows.append(dict(**meta,status=p['status']));continue
    t=truth[q['future_window_id']];forecast=p['forecast'];measurement=measure_forecast(forecast['positions'],t['projected_stream'],t['reference_cuts']);outcomes=measurement.pop('position_outcomes');forced_units={c['newly_observed_unit'] for c in forecast['forced_extensions']};forced_positions=[i for i,v in enumerate(forecast['positions']) if v['unit'] in forced_units and v['status']=='EMIT'];rows.append(dict(**meta,status='COMPLETE',**measurement,new_input_units=forecast['new_input_units'],conditional_extension_certificates=forecast['forced_extensions'],forced_emitted_positions=len(forced_positions),forced_correct_positions=sum(outcomes[i]=='CORRECT' for i in forced_positions),forced_wrong_positions=sum(outcomes[i]=='WRONG' for i in forced_positions),saved_key_count=forecast['saved_key_count'],no_new_fitting=True,no_worddivision_prediction_claim=True))
    for i,outcome in enumerate(outcomes):
        if outcome!='CORRECT':errors.append(dict(query_id=qid,future_window_id=q['future_window_id'],position=i,outcome=outcome,expected_character=t['projected_stream'][i],emitted_character=forecast['positions'][i]['emitted_character'],unit=forecast['positions'][i]['unit'],**origins[q['future_window_id']][i]))
groups=[]
for keyset in sorted({q['keyset_id'] for q in queries}):
    for mode in ['OBSERVED_ONLY','SINGLE_REMAINDER_EXTENSION']:
        group=[r for r in rows if r['keyset_id']==keyset and r['mode']==mode and r['status']=='COMPLETE'];totals={field:sum(r[field] for r in group) for field in ['correct_emissions','wrong_emissions','abstentions_unseen','abstentions_ambiguous','total_positions','emitted_positions','exact_reference_word_occurrences','reference_words','forced_emitted_positions','forced_correct_positions','forced_wrong_positions']};n=totals['total_positions'];em=totals['emitted_positions'];groups.append(dict(keyset_id=keyset,mode=mode,forecast_windows=len(group),**totals,coverage_fraction=fraction_record(Fraction(em,n)) if n else None,conditional_emission_accuracy=fraction_record(Fraction(totals['correct_emissions'],em)) if em else None,all_positions_correct_fraction=fraction_record(Fraction(totals['correct_emissions'],n)) if n else None,whole_exact_windows=sum(r['exact_entire_stream'] for r in group)))
summary=dict(queries=len(rows),status_counts=dict(Counter(r['status'] for r in rows)),unique_future_windows=2,unique_future_source_word_occurrences=480,whole_exact_query_conditions=sum(r.get('exact_entire_stream',False) for r in rows),query_conditions_with_forced_extensions=sum(bool(r.get('conditional_extension_certificates')) for r in rows),forced_emitted_positions=sum(r.get('forced_emitted_positions',0) for r in rows),forced_correct_positions=sum(r.get('forced_correct_positions',0) for r in rows),forced_wrong_positions=sum(r.get('forced_wrong_positions',0) for r in rows),error_or_abstention_ledger_rows=len(errors),no_new_fitting_or_native_claim=True,dependent_keyset_and_mode_conditions_not_independent_trials=True)
out=Path('results/E705/v1/EVALUATION');out.mkdir(parents=True,exist_ok=False);dump(out/'all_query_outcomes.json',rows);dump(out/'per_keyset_mode_aggregates.json',groups);savegz(out/'every_error_and_abstention_with_raw_origins.jsonl.gz',errors);dump(out/'summary.json',summary);print(summary);print([{k:g[k] for k in ['keyset_id','mode','correct_emissions','wrong_emissions','abstentions_unseen','forced_wrong_positions','whole_exact_windows']} for g in groups])
