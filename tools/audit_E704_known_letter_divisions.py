from pathlib import Path
from fractions import Fraction
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E703_reverse_boundary_oracle import reverse_viterbi
from tools.E695_independent_literal_oracle import IndependentPrior
for n in ['preregistration','code_freeze','input_freeze','prediction_freeze','evaluation_code_freeze','evaluation_output_freeze']:verify_bindings(load('data/metadata/E704_'+n+'.json')['bindings'])
cfg=load('data/metadata/E704_preregistration.json');wanted={i for start in cfg['window_starts'] for i in range(start,start+240)};selected={};ordinal=0;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes()
with gzip.open('results/E651/v1/SOURCE/all_spans.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        s=json.loads(line)
        if s['kind']!='WORD':continue
        if ordinal in wanted:assert raw[s['start_byte']:s['end_byte']].decode('utf8')==s['text'];selected[ordinal]=s
        ordinal+=1
        if ordinal>max(wanted):break
assert len(selected)==480;model=load('results/E700/v1/MODELS/frozen_models.json')['WORD_SPACE_M2'];prior=IndependentPrior(model);queries=read('results/E704/v1/INPUT/letterstream_requests.jsonl.gz');truth={r['window_id']:r for r in read('results/E704/v1/INPUT/reference_cuts_only.jsonl.gz')};metrics={(r['window_id'],r['method']):r for r in load('results/E704/v1/EVALUATION/per_window_method_metrics.json')};comparisons={r['window_id']:r for r in load('results/E704/v1/EVALUATION/teacher_rendering_comparisons.json')};witness_evals={(r['window_id'],r['witness_index']):r for r in load('results/E704/v1/EVALUATION/stored_witness_metrics.json')};audits=[]
def frec(v):return dict(numerator=str(v.numerator),denominator=str(v.denominator))
def independently_measured(cuts,ref,n):
    assert cuts and cuts[-1]==n and cuts==sorted(set(cuts)) and cuts[0]>0;p=set(cuts)-{n};r=set(ref)-{n};tp=len(p.intersection(r));fp=len(p.difference(r));fn=len(r.difference(p));ps=set(zip([0]+cuts[:-1],cuts));rs=set(zip([0]+ref[:-1],ref));return dict(boundary_true_positives=tp,boundary_false_positives=fp,boundary_false_negatives=fn,boundary_precision=frec(Fraction(tp,len(p))) if p else None,boundary_recall=frec(Fraction(tp,len(r))) if r else None,boundary_F1=frec(Fraction(2*tp,len(p)+len(r))) if p or r else None,matching_token_spans=len(ps.intersection(rs)),predicted_tokens=len(cuts),reference_tokens=len(ref),exact_cut_list_match=cuts==ref)
for q,start in zip(queries,cfg['window_starts'],strict=True):
    wid=q['window_id'];t=truth[wid];source=[selected[i] for i in range(start,start+240)];words=[s['text'] for s in source];text=''.join(words);cuts=[];n=0
    for w in words:n+=len(w);cuts.append(n)
    assert q['oracle_letterstream']==text and t['original_words']==words and t['reference_cuts']==cuts
    for saved,s in zip(t['source_records'],source,strict=True):
        p=saved['projection'];assert saved['source_span_index']==s['index'] and (p['raw_text'],p['projected_word'],p['source_start_byte'],p['source_end_byte'])==(s['text'],s['text'],s['start_byte'],s['end_byte'])
    with gzip.open('results/E704/v1/PREDICTIONS/'+wid+'.json.gz','rt',encoding='utf8') as f:p=json.load(f)
    independent=reverse_viterbi(text,model)
    for field in independent:assert p['reader_result'][field]==independent[field]
    assert p['primary_M2_cuts']==independent['best_cut_witnesses'][0];assert p['FIXED_TRAIN_MEAN_PERIOD_cuts']==list(range(4,n,4))+[n] and p['NO_INTERNAL_GAPS_cuts']==[n];sourcevalue=prior.score(' '.join(words));best=independent['maximum_rendering_probability'];bestvalue=Fraction(int(best['numerator']),int(best['denominator']));assert sourcevalue<=bestvalue;c=comparisons[wid];assert c['teacher_spaced_string_probability']==frec(sourcevalue) and c['teacher_is_one_global_best_rendering']==(sourcevalue==bestvalue) and c['all_best_renderings']==independent['best_rendering_count']
    for method,predicted in [('M2_VITERBI_FIRST',p['primary_M2_cuts']),('FIXED_TRAIN_MEAN_PERIOD',p['FIXED_TRAIN_MEAN_PERIOD_cuts']),('NO_INTERNAL_GAPS',[n])]:
        expected=independently_measured(predicted,cuts,n);row=metrics[wid,method];assert row['cuts']==predicted
        for field,value in expected.items():assert row[field]==value,field
    for i,predicted in enumerate(independent['best_cut_witnesses']):
        expected=independently_measured(predicted,cuts,n)
        for field,value in expected.items():assert witness_evals[wid,i][field]==value,field
    audits.append(dict(window_id=wid,source_rawbytes_reference_and_letter_inputs_verified=True,all_maxima_ties_witnesses_teacher_membership_and_metrics_verified=True))
aggregates=load('results/E704/v1/EVALUATION/micro_aggregates.json')
for a in aggregates:
    group=[r for r in metrics.values() if r['method']==a['method']];tp=sum(r['boundary_true_positives'] for r in group);fp=sum(r['boundary_false_positives'] for r in group);fn=sum(r['boundary_false_negatives'] for r in group);assert a['boundary_true_positives']==tp and a['boundary_false_positives']==fp and a['boundary_false_negatives']==fn;assert a['boundary_precision']==(frec(Fraction(tp,tp+fp)) if tp+fp else None) and a['boundary_recall']==(frec(Fraction(tp,tp+fn)) if tp+fn else None) and a['boundary_F1']==(frec(Fraction(2*tp,2*tp+fp+fn)) if 2*tp+fp+fn else None)
    for field in ['matching_token_spans','predicted_tokens','reference_tokens']:assert a[field]==sum(r[field] for r in group)
    assert a['exact_windows']==sum(r['exact_cut_list_match'] for r in group)
out=Path('results/E704/v1/AUDIT');out.mkdir(parents=True,exist_ok=False);dump(out/'all_window_audits.json',audits);dump(out/'summary.json',dict(all_complete=True,windows=len(audits),source_words_verified=480,independent_reverse_maxima_counts_witnesses_and_teacher_membership=True,all_metrics_and_baselines_independently_verified=True,oracle_letters_not_keyrecovery=True,no_native_claim=True));print(load(out/'summary.json'))
