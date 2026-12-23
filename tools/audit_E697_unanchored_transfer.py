from pathlib import Path
from collections import Counter
from fractions import Fraction
from datetime import datetime,timezone
import sys,gzip,json,random,time,traceback
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E696_independent_search import replay
from tools.E695_independent_literal_oracle import IndependentPrior
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','books_freeze','input_freeze','prediction_freeze','evaluation_code_freeze','evaluation_output_freeze']:verify_bindings(load('data/metadata/E697_'+n+'.json')['bindings'])
cfg=load('data/metadata/E697_preregistration.json');d=load('results/E697/v1/DESIGN/private_codebooks.json');alphabet=load('results/E695/v1/MODELS/design.json')['alphabet'];assert alphabet==d['alphabet'];model=load('results/E695/v1/MODELS/frozen_models.json')['M2'];assert model['order']==2 and model['pseudocount']==[1,10] and model['training_characters']==87574;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();wanted={i for start in cfg['window_starts'] for i in range(start,start+240)};selected={};ordinal=0
with gzip.open('results/E651/v1/SOURCE/all_spans.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        s=json.loads(line)
        if s['kind']!='WORD':continue
        if ordinal in wanted:assert raw[s['start_byte']:s['end_byte']].decode('utf8')==s['text'];selected[ordinal]=s
        ordinal+=1
        if ordinal>max(wanted):break
assert len(selected)==480;books={};rng=random.Random(697)
for wi,start in enumerate(cfg['window_starts']):
    actions=['LIT:'+c for c in alphabet]+['NULL','COPY'];labels=[f'W{wi}_C{i:02d}' for i in range(len(actions))];rng.shuffle(labels);books[start]=dict(zip(actions,labels,strict=True));assert next(b['symbol_by_action'] for b in d['codebooks'] if b['window_start']==start)==books[start]
queries=read('results/E697/v1/INPUT/requests.jsonl.gz');truth={r['query_id']:r for r in read('results/E697/v1/INPUT/truth_only.jsonl.gz')};sourcewindows={r['query_id']:r for r in load('results/E697/v1/INPUT/raw_source_windows.json')};evals={r['query_id']:r for r in load('results/E697/v1/EVALUATION/all_query_outcomes.json')};candidate_evals={(r['query_id'],r['candidate_index']):r for r in load('results/E697/v1/EVALUATION/all_retained_candidate_evaluations.json')};prior=IndependentPrior(model);out=Path('results/E697/v1/AUDIT');out.mkdir(parents=True,exist_ok=False);begun=time.monotonic();audits=[];stop=None;totalproposals=0;maxerror=0.0
frac=lambda r:Fraction(int(r['numerator']),int(r['denominator']))
for q in queries:
    if time.monotonic()-begun>=600:stop='AUDIT_PHASE_TIME';break
    qid=q['query_id'];t=truth[qid];source=[selected[i] for i in range(q['window_start'],q['window_start']+q['word_count'])];words=[s['text'] for s in source];text=''.join(words);teacher={books[q['window_start']]['LIT:'+c]:dict(kind='LITERAL',text=c) for c in set(text)};units=[books[q['window_start']]['LIT:'+c] for c in text];assert q['search_request']==dict(units=units,alphabet=alphabet);assert t['projected_stream']==text and t['original_words']==words and t['teacher_observed_key']==teacher;assert t['known_observed_literal_symbols']==[] and len(t['unknown_observed_symbols'])==len(teacher)
    for saved,span in zip(sourcewindows[qid]['source_records'],source,strict=True):
        p=saved['projection'];assert saved['source_span_index']==span['index'] and (p['raw_text'],p['projected_word'],p['source_start_byte'],p['source_end_byte'])==(span['text'],span['text'],span['start_byte'],span['end_byte'])
    cuts=[];n=0
    for w in words:n+=len(w);cuts.append(n)
    assert cuts==t['original_word_boundaries']
    with gzip.open('results/E697/v1/PREDICTIONS/'+qid+'.json.gz','rt',encoding='utf8') as f:record=json.load(f)
    r=record['result'];assert r['seed']==697000+q['query_ordinal'] and r['restarts']==8 and r['steps_per_restart']==10000 and r['global_optimum_proven'] is False and r['global_uniqueness_proven'] is False;columns=sorted(set(units));assert columns==r['observed_columns'];truthkey=[alphabet.index(teacher[u]['text']) for u in columns];teacherscore=prior.score(text);bestscore=frac(r['best_retained_exact_score']);best=[];teacherfound=False
    for c in r['retained_candidates']:
        assert len(c['key_indices'])==len(columns) and len(set(c['key_indices']))==len(columns);mapping={u:alphabet[c['key_indices'][i]] for i,u in enumerate(columns)};decoded=''.join(mapping[u] for u in units);assert decoded==c['projected_text'];value=prior.score(decoded);assert value==frac(c['exact_score']);same=c['key_indices']==truthkey;teacherfound|=same;e=candidate_evals[qid,c['candidate_index']];assert e['teacher_key']==same and e['teacher_letterstream']==(decoded==text);assert e['correct_observed_mappings']==sum(a==b for a,b in zip(c['key_indices'],truthkey,strict=True));assert e['correct_character_positions']==sum(a==b for a,b in zip(decoded,text,strict=True));assert e['score_vs_teacher']==(value>teacherscore)-(value<teacherscore);assert e['best_retained']==(value==bestscore)
        if value==bestscore:best.append(e)
    e=evals[qid];comparison=(bestscore>teacherscore)-(bestscore<teacherscore);alltrue=all(row['teacher_letterstream'] for row in best);category='TRUE_BEST_RETAINED' if alltrue else 'PRIOR_MISSELECTS_WITNESS' if comparison>0 else 'PRIOR_TIE_WITNESS' if comparison==0 else 'SEARCH_INSUFFICIENT';assert e['diagnostic_category']==category and e['teacher_found_among_retained']==teacherfound and e['all_best_retained_texts_true']==alltrue;assert e['teacher_exact_score']==dict(numerator=str(teacherscore.numerator),denominator=str(teacherscore.denominator)) and e['best_vs_teacher']==comparison;assert e['best_correct_observed_mappings_range']==[min(b['correct_observed_mappings'] for b in best),max(b['correct_observed_mappings'] for b in best)];assert e['best_correct_character_positions_range']==[min(b['correct_character_positions'] for b in best),max(b['correct_character_positions'] for b in best)]
    before=time.monotonic()
    try:
        trace_audit=replay(units,alphabet,model,r);confirmed=True;totalproposals+=trace_audit['proposal_count'];maxerror=max(maxerror,trace_audit['maximum_log_delta_discrepancy'])
    except AssertionError:
        trace_audit=dict(status='UNCONFIRMED_REPLAY_MISMATCH',error=traceback.format_exc());confirmed=False
    audit=dict(query_id=qid,source_byte_book_domain_roundtrip_verified=True,all_retained_exact_scores_and_evaluations_verified=True,proposal_replay_confirmed=confirmed,trace_audit=trace_audit,seconds=time.monotonic()-before);dump(out/(qid+'.json'),audit);audits.append(audit);print(dict(query=qid,proposal_replay=confirmed,seconds=round(time.monotonic()-before,2)),flush=True)
summary=load('results/E697/v1/EVALUATION/summary.json');assert summary['diagnostic_categories']==dict(Counter(r['diagnostic_category'] for r in evals.values()));dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=len(audits)==len(queries) and all(a['proposal_replay_confirmed'] for a in audits),queries_audited=len(audits),unprocessed_query_ids=[q['query_id'] for q in queries if q['query_id'] not in {a['query_id'] for a in audits}],stop_reason=stop,independent_proposals_replayed=totalproposals,maximum_log_delta_discrepancy=maxerror,all_saved_candidate_scores_and_truth_comparisons_verified=True,seconds=time.monotonic()-begun));print(load(out/'summary.json'))
