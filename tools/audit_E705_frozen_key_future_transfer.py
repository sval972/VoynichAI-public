from pathlib import Path
from fractions import Fraction
from collections import Counter
from datetime import datetime,timezone
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E705_independent_literal_prediction import direct_forecast
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze','keysets_freeze','input_freeze','prediction_freeze','evaluation_code_freeze','evaluation_output_freeze']:verify_bindings(load('data/metadata/E705_'+n+'.json')['bindings'])
for c in read('results/E705/v1/QUALIFICATION/all_forecast_questions.jsonl.gz'):assert direct_forecast(c['units'],c['saved_keys'],c['alphabet'],c['mode'])==c['result']
cfg=load('data/metadata/E705_preregistration.json');keysets={k['keyset_id']:k for k in load('results/E705/v1/KEYSETS/frozen_learned_keysets.json')};original_queries=read('results/E702/v1/INPUT/requests.jsonl.gz');assert set(keysets)=={q['query_id'] for q in original_queries}
def endpoints(r):
    e=r['binary_exponent'];p=Fraction(2**e) if e>=0 else Fraction(1,2**(-e));return r['lower_integer']*p,r['upper_integer']*p
frac=lambda r:Fraction(int(r['numerator']),int(r['denominator']))
for q in original_queries:
    k=keysets[q['query_id']]
    with gzip.open('results/E702/v1/PREDICTIONS/'+q['query_id']+'.json.gz','rt',encoding='utf8') as f:r=json.load(f)['result']
    if q['model_name']=='BASE_CONTINUOUS_M2':
        maximum=max(frac(c['exact_score']) for c in r['retained_candidates']);keys=sorted({tuple(c['key_indices']) for c in r['retained_candidates'] if frac(c['exact_score'])==maximum})
    else:
        maximum_lower=max(endpoints(c['probability_interval'])[0] for c in r['retained_candidates']);keys=sorted({tuple(c['key_indices']) for c in r['retained_candidates'] if endpoints(c['probability_interval'])[1]>=maximum_lower})
    expected=[{u:r['candidate_alphabet'][key[i]] for i,u in enumerate(r['observed_columns'])} for key in keys];assert expected==k['keys'] and r['observed_columns']==k['observed_columns'] and r['candidate_alphabet']==k['alphabet']
wanted={i for start in cfg['future_window_starts'] for i in range(start,start+240)};selected={};ordinal=0;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes()
with gzip.open('results/E651/v1/SOURCE/all_spans.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        s=json.loads(line)
        if s['kind']!='WORD':continue
        if ordinal in wanted:assert raw[s['start_byte']:s['end_byte']].decode('utf8')==s['text'];selected[ordinal]=s
        ordinal+=1
        if ordinal>max(wanted):break
assert len(selected)==480;books=load('results/E702/v1/DESIGN/private_codebooks.json');truth={r['future_window_id']:r for r in read('results/E705/v1/INPUT/future_truth_only.jsonl.gz')};requests=read('results/E705/v1/INPUT/forecast_requests.jsonl.gz');evaluations={r['query_id']:r for r in load('results/E705/v1/EVALUATION/all_query_outcomes.json')};expected_errors=[];audits=[];frec=lambda v:dict(numerator=str(v.numerator),denominator=str(v.denominator))
for q in requests:
    qid=q['query_id'];t=truth[q['future_window_id']];source=[selected[i] for i in range(q['future_start'],q['future_start']+240)];words=[s['text'] for s in source];text=''.join(words);assert text==t['projected_stream'] and words==t['original_words'];cuts=[];n=0;origins=[]
    for wi,(word,saved,span) in enumerate(zip(words,t['source_records'],source,strict=True)):
        n+=len(word);cuts.append(n);p=saved['projection'];assert saved['source_span_index']==span['index'] and (p['raw_text'],p['projected_word'],p['source_start_byte'],p['source_end_byte'])==(span['text'],span['text'],span['start_byte'],span['end_byte'])
        for ci,char in enumerate(word):
            start=span['start_byte']+len(word[:ci].encode('utf8'));end=start+len(char.encode('utf8'));assert raw[start:end].decode('utf8')==char;origins.append(dict(source_word_index=wi,source_character_index_in_word=ci,source_span_index=span['index'],source_start_byte=start,source_end_byte=end))
    assert cuts==t['reference_cuts'];book=next(b['symbol_by_action'] for b in books['codebooks'] if b['window_start']==q['discovery_start']);units=[book['LIT:'+c] for c in text];assert q['units']==units;keyset=keysets[q['keyset_id']];expected=direct_forecast(units,keyset['keys'],keyset['alphabet'],q['mode'])
    with gzip.open('results/E705/v1/PREDICTIONS/'+qid+'.json.gz','rt',encoding='utf8') as f:p=json.load(f)
    assert p['status']=='COMPLETE' and p['forecast']==expected;e=evaluations[qid];correct=[];counts=Counter();forced_units={c['newly_observed_unit'] for c in expected['forced_extensions']};forced_correct=forced_wrong=0
    for i,(record,char) in enumerate(zip(expected['positions'],text,strict=True)):
        if record['status']=='EMIT':outcome='CORRECT' if record['emitted_character']==char else 'WRONG'
        else:outcome=record['status']
        counts[outcome]+=1;correct.append(outcome=='CORRECT')
        if record['unit'] in forced_units and record['status']=='EMIT':forced_correct+=int(outcome=='CORRECT');forced_wrong+=int(outcome=='WRONG')
        if outcome!='CORRECT':expected_errors.append(dict(query_id=qid,future_window_id=q['future_window_id'],position=i,outcome=outcome,expected_character=char,emitted_character=record['emitted_character'],unit=record['unit'],**origins[i]))
    for field,status in [('correct_emissions','CORRECT'),('wrong_emissions','WRONG'),('abstentions_unseen','ABSTAIN_UNSEEN_UNIT'),('abstentions_ambiguous','AMBIGUOUS_SAVED_KEYS')]:assert e[field]==counts[status]
    emitted=counts['CORRECT']+counts['WRONG'];assert e['total_positions']==len(text) and e['emitted_positions']==emitted and e['coverage_fraction']==frec(Fraction(emitted,len(text))) and e['all_positions_correct_fraction']==frec(Fraction(counts['CORRECT'],len(text)));assert e['conditional_emission_accuracy']==(frec(Fraction(counts['CORRECT'],emitted)) if emitted else None);assert e['exact_entire_stream']==all(correct);starts=[0]+cuts[:-1];wordcorrect=sum(all(correct[a:b]) for a,b in zip(starts,cuts,strict=True));assert e['exact_reference_word_occurrences']==wordcorrect and e['reference_words']==240;assert e['conditional_extension_certificates']==expected['forced_extensions'] and e['forced_correct_positions']==forced_correct and e['forced_wrong_positions']==forced_wrong and e['forced_emitted_positions']==forced_correct+forced_wrong
    audits.append(dict(query_id=qid,all_source_bytes_frozen_maps_encoding_forecast_and_metrics_verified=True,source_positions=len(text),correct=counts['CORRECT'],wrong=counts['WRONG'],abstentions=counts['ABSTAIN_UNSEEN_UNIT']+counts['AMBIGUOUS_SAVED_KEYS']))
assert expected_errors==read('results/E705/v1/EVALUATION/every_error_and_abstention_with_raw_origins.jsonl.gz');groups=load('results/E705/v1/EVALUATION/per_keyset_mode_aggregates.json')
for g in groups:
    members=[r for r in evaluations.values() if r['keyset_id']==g['keyset_id'] and r['mode']==g['mode']];assert len(members)==g['forecast_windows']==2
    for field in ['correct_emissions','wrong_emissions','abstentions_unseen','abstentions_ambiguous','total_positions','emitted_positions','exact_reference_word_occurrences','reference_words','forced_emitted_positions','forced_correct_positions','forced_wrong_positions']:assert g[field]==sum(r[field] for r in members)
    n=g['total_positions'];em=g['emitted_positions'];assert g['coverage_fraction']==frec(Fraction(em,n)) and g['all_positions_correct_fraction']==frec(Fraction(g['correct_emissions'],n)) and g['conditional_emission_accuracy']==(frec(Fraction(g['correct_emissions'],em)) if em else None);assert g['whole_exact_windows']==sum(r['exact_entire_stream'] for r in members)
s=load('results/E705/v1/EVALUATION/summary.json');assert s['whole_exact_query_conditions']==sum(r['exact_entire_stream'] for r in evaluations.values()) and s['forced_wrong_positions']==sum(r['forced_wrong_positions'] for r in evaluations.values()) and s['forced_correct_positions']==sum(r['forced_correct_positions'] for r in evaluations.values()) and s['error_or_abstention_ledger_rows']==len(expected_errors)
out=Path('results/E705/v1/AUDIT');out.mkdir(parents=True,exist_ok=False);dump(out/'all_query_audits.json',audits);dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=len(audits)==16,queries=len(audits),frozen_keysets_rederived_from_all_saved_candidates=4,synthetic_questions_rechecked=1024,raw_future_WORD_spans_verified=480,all_forecasts_extensions_metrics_and_error_origins_independently_verified=True,error_or_abstention_rows=len(expected_errors),no_refitting_or_native_claim=True));print(load(out/'summary.json'))
