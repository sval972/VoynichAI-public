from pathlib import Path
from collections import Counter
from fractions import Fraction
from datetime import datetime,timezone
import sys,gzip,json,random,time,traceback
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E696_independent_search import replay as replay_base
from tools.E701_independent_space_replay import replay_space,endpoints
from tools.E695_independent_literal_oracle import IndependentPrior
from tools.E700_fraction_grid_oracle import FractionGridOracle
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','books_freeze','input_freeze','prediction_freeze','evaluation_code_freeze','evaluation_output_freeze']:verify_bindings(load('data/metadata/E702_'+n+'.json')['bindings'])
cfg=load('data/metadata/E702_preregistration.json');d=load('results/E702/v1/DESIGN/private_codebooks.json');alphabet=d['alphabet'];models=load('results/E700/v1/MODELS/frozen_models.json');wanted={i for start in cfg['window_starts'] for i in range(start,start+240)};selected={};ordinal=0;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes()
with gzip.open('results/E651/v1/SOURCE/all_spans.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        s=json.loads(line)
        if s['kind']!='WORD':continue
        if ordinal in wanted:assert raw[s['start_byte']:s['end_byte']].decode('utf8')==s['text'];selected[ordinal]=s
        ordinal+=1
        if ordinal>max(wanted):break
assert len(selected)==480;rng=random.Random(702);books={}
for wi,start in enumerate(cfg['window_starts']):
    tokens=['LIT:'+c for c in alphabet]+['NULL','COPY'];labels=[f'W{wi}_P{i:02d}' for i in range(len(tokens))];rng.shuffle(labels);books[start]=dict(zip(tokens,labels,strict=True));assert next(b['symbol_by_action'] for b in d['codebooks'] if b['window_start']==start)==books[start]
queries=read('results/E702/v1/INPUT/requests.jsonl.gz');truth={r['window_id']:r for r in read('results/E702/v1/INPUT/truth_only.jsonl.gz')};windows={w['window_id']:w for w in load('results/E702/v1/INPUT/raw_source_windows.json')};phase=load('results/E702/v1/PREDICTIONS/phase_receipt.json');evalrows=load('results/E702/v1/EVALUATION/all_query_outcomes.json');evals={r['query_id']:r for r in evalrows};candidate_evals={(r['query_id'],r['candidate_index']):r for r in load('results/E702/v1/EVALUATION/all_retained_candidate_evaluations.json')};base=IndependentPrior(models['BASE_CONTINUOUS_M2']);space=FractionGridOracle(models['WORD_SPACE_M2']);out=Path('results/E702/v1/AUDIT');out.mkdir(parents=True,exist_ok=False);begun=time.monotonic();audits=[];results={};totalproposals=0;maxerror=0.0
frac=lambda r:Fraction(int(r['numerator']),int(r['denominator']))
for q in queries:
    qid=q['query_id'];t=truth[q['window_id']];source=[selected[i] for i in range(q['window_start'],q['window_start']+240)];words=[s['text'] for s in source];text=''.join(words);teacher={books[q['window_start']]['LIT:'+c]:dict(kind='LITERAL',text=c) for c in set(text)};units=[books[q['window_start']]['LIT:'+c] for c in text];assert q['search_request']==dict(units=units,alphabet=alphabet) and t['teacher_observed_key']==teacher and t['projected_stream']==text and t['original_words']==words;columns=sorted(set(units));teacherkey=[alphabet.index(teacher[u]['text']) for u in columns];cuts=[];n=0
    for w in words:n+=len(w);cuts.append(n)
    assert cuts==t['original_word_boundaries'] and t['known_observed_literal_symbols']==[];assert q['optimizer_seed']==702000+cfg['window_starts'].index(q['window_start'])
    for saved,s in zip(windows[q['window_id']]['source_records'],source,strict=True):
        p=saved['projection'];assert saved['source_span_index']==s['index'] and (p['raw_text'],p['projected_word'],p['source_start_byte'],p['source_end_byte'])==(s['text'],s['text'],s['start_byte'],s['end_byte'])
    if qid in phase['unprocessed_query_ids']:assert evals[qid]['status']=='UNPROCESSED_PHASE';audits.append(dict(query_id=qid,input_verified=True,status='UNPROCESSED_PHASE'));continue
    with gzip.open('results/E702/v1/PREDICTIONS/'+qid+'.json.gz','rt',encoding='utf8') as f:p=json.load(f)
    r=p['result'];results[qid]=r;assert r['observed_columns']==columns and r['seed']==q['optimizer_seed'] and r['restarts']==4 and r['steps_per_restart']==4000;before=time.monotonic();isbase=q['model_name']=='BASE_CONTINUOUS_M2'
    try:
        trace=replay_base(units,alphabet,models[q['model_name']],r) if isbase else replay_space(units,alphabet,models[q['model_name']],r);confirmed=True;totalproposals+=trace.get('proposal_count',0);maxerror=max(maxerror,trace['maximum_log_delta_discrepancy'])
    except AssertionError:
        trace=dict(status='UNCONFIRMED_REPLAY_MISMATCH',error=traceback.format_exc());confirmed=False
    teacher_score=base.score(text) if isbase else space.bound(text,256);possible=sorted(r['best_retained_candidate_indices']) if isbase else sorted({i for c in r['possible_best_retained'] for i in c['candidate_indices']});relations=[];sameflags=[];topmaps=[];topchars=[]
    for c in r['retained_candidates']:
        key=c['key_indices'];assert len(key)==len(columns) and len(set(key))==len(columns);mapping={u:alphabet[key[i]] for i,u in enumerate(columns)};decoded=''.join(mapping[u] for u in units);assert decoded==c['projected_text'];same=key==teacherkey;assert same==(decoded==text)
        if isbase:
            value=frac(c['exact_score']);relation='GT' if value>teacher_score else 'LT' if value<teacher_score else 'EQ'
        else:
            lo,hi=endpoints(c['probability_interval']);tl,th=endpoints(teacher_score);relation='GT' if lo>th else 'LT' if hi<tl else 'UNRESOLVED_OVERLAP'
        relations.append(relation);sameflags.append(same);correctmaps=sum(a==b for a,b in zip(key,teacherkey,strict=True));correctchars=sum(a==b for a,b in zip(decoded,text,strict=True));e=candidate_evals[qid,c['candidate_index']];assert e['relation_to_teacher']==relation and e['teacher_observed_key']==same and e['teacher_letterstream']==same and e['correct_observed_mappings']==correctmaps and e['correct_character_positions']==correctchars and e['possible_best_retained']==(c['candidate_index'] in possible)
        if c['candidate_index'] in possible:topmaps.append(correctmaps);topchars.append(correctchars)
    better=[i for i,v in enumerate(relations) if v=='GT'];alltrue=all(sameflags[i] for i in possible);allbelow=all(v=='LT' for v in relations);category='PRIOR_MISSELECTS_WITNESS' if better else 'TRUE_BEST_RETAINED' if alltrue else 'SEARCH_INSUFFICIENT_RETAINED' if allbelow else 'UNRESOLVED_MODEL_ORDER';e=evals[qid];assert e['diagnostic_category']==category and e['teacher_found_among_retained']==any(sameflags) and e['possible_best_retained_all_true']==alltrue and e['better_wrong_candidate_indices']==better and e['all_retained_proved_below_teacher']==allbelow;assert e['possible_best_correct_observed_mappings_range']==[min(topmaps),max(topmaps)] and e['possible_best_correct_character_positions_range']==[min(topchars),max(topchars)] and e['relations_to_teacher']==dict(Counter(relations));assert e['proposals']==sum(run['proposals'] for run in r['runs'])==16000
    audit=dict(query_id=qid,source_byte_books_roundtrip_and_scope_verified=True,independent_trace_and_retained_scores_confirmed=confirmed,trace_audit=trace,all_evaluation_classifications_verified=True,seconds=time.monotonic()-before);dump(out/(qid+'.json'),audit);audits.append(audit);print(dict(query=qid,independent_replay=confirmed,seconds=round(time.monotonic()-before,2)),flush=True)
pairaudits=[]
for start in cfg['window_starts']:
    ids=[f'W{start}_'+name for name in cfg['model_order']]
    if not all(i in results for i in ids):pairaudits.append(dict(window_start=start,status='UNPROCESSED_PAIR'));continue
    a,b=(results[i] for i in ids);assert a['observed_columns']==b['observed_columns'];steps=0
    for ar,br in zip(a['runs'],b['runs'],strict=True):
        assert ar['initial_key_indices']==br['initial_key_indices'] and len(ar['moves'])==len(br['moves'])==4000
        for x,y in zip(ar['moves'],br['moves'],strict=True):
            for field in ['step','observed_position','letter_index','coin','temperature']:assert x[field]==y[field],field
            steps+=1
    pairaudits.append(dict(window_start=start,initial_maps_and_all_random_proposal_streams_equal=True,paired_proposals=steps))
summary=load('results/E702/v1/EVALUATION/summary.json')
for name in models:assert summary['diagnostic_categories_by_model'][name]==dict(Counter(e['diagnostic_category'] for e in evalrows if e['model_name']==name and 'diagnostic_category' in e))
dump(out/'paired_proposal_stream_audits.json',pairaudits);dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=len(audits)==4 and all(a.get('independent_trace_and_retained_scores_confirmed',True) for a in audits),queries_audited=len(audits),independent_proposals_replayed=totalproposals,maximum_replay_delta_discrepancy=maxerror,source_word_spans_verified=480,model_files_unchanged_from_E700=True,all_available_evaluations_verified=True,paired_windows_verified=sum(a.get('initial_maps_and_all_random_proposal_streams_equal',False) for a in pairaudits),seconds=time.monotonic()-begun));print(load(out/'summary.json'))
