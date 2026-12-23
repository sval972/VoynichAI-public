from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
from math import factorial
import sys,gzip,json,random,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E695_independent_literal_oracle import IndependentPrior,independent_injections
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from fractions import Fraction
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze','models_freeze','input_freeze','prediction_freeze','evaluation_code_freeze','evaluation_output_freeze']:verify_bindings(load('data/metadata/E695_'+n+'.json')['bindings'])
cfg=load('data/metadata/E695_preregistration.json');design=load('results/E695/v1/MODELS/design.json');models=load('results/E695/v1/MODELS/frozen_models.json');raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();wanted={i for s in cfg['window_starts'] for i in range(s,s+24)};selected={};training=[];ordinal=0
with gzip.open('results/E651/v1/SOURCE/all_spans.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        r=json.loads(line)
        if r['kind']!='WORD':continue
        if ordinal<20000:training.append(r['text'])
        if ordinal in wanted:assert raw[r['start_byte']:r['end_byte']].decode('utf8')==r['text'];selected[ordinal]=r
        ordinal+=1
        if ordinal>max(wanted):break
assert len(training)==20000 and len(selected)==48;strings=[''.join(training[i:i+24]) for i in range(0,20000,24)];assert strings==load('results/E695/v1/MODELS/training_strings.json');freq=Counter(''.join(training));alphabet=sorted(freq);ranked=sorted(freq,key=lambda c:(-freq[c],c));assert alphabet==design['alphabet'] and ranked==design['withholding_order'] and dict(sorted(freq.items()))==design['letter_counts']
for name,order in [('U0',0),('M2',2)]:
    counts=defaultdict(Counter)
    for s in strings:
        history=['<BOS>']*order
        for c in [*s,'<EOS>']:
            context=tuple(history[-order:]) if order else ();counts[context][c]+=1;history.append(c)
    expected=dict(schema='EXACT_CHARACTER_PRIOR_V1',order=order,pseudocount=[1,10],alphabet=alphabet+['<EOS>','<UNK>'],bos='<BOS>',eos='<EOS>',unk='<UNK>',training_lines=len(strings),training_characters=sum(len(s) for s in strings),context_counts=[dict(context=list(ctx),outcomes=[[c,n] for c,n in sorted(counter.items())],total=sum(counter.values())) for ctx,counter in sorted(counts.items())],no_probe_or_language_identification_claim=True);assert expected==models[name]
rng=random.Random(695);books={}
for wi,start in enumerate(cfg['window_starts']):
    tokens=['LIT:'+c for c in alphabet]+['NULL','COPY'];labels=[f'W{wi}_U{i:02d}' for i in range(len(tokens))];rng.shuffle(labels);book=dict(zip(tokens,labels,strict=True));books[start]=book;assert next(b['symbol_by_action'] for b in design['codebooks'] if b['window_start']==start)==book
for w in load('results/E695/v1/INPUT/raw_source_windows.json'):
    for j,r in enumerate(w['source_records']):
        s=selected[w['window_start']+j];p=r['projection'];assert r['source_span_index']==s['index'];assert (p['raw_text'],p['projected_word'],p['source_start_byte'],p['source_end_byte'])==(s['text'],s['text'],s['start_byte'],s['end_byte'])
queries=read('results/E695/v1/INPUT/requests.jsonl.gz');truth={r['query_id']:r for r in read('results/E695/v1/INPUT/truth_only.jsonl.gz')};evalrows=load('results/E695/v1/EVALUATION/all_model_outcomes.json');evaluations={(r['query_id'],r['model']):r for r in evalrows};expected_winners=[];priors={k:IndependentPrior(m) for k,m in models.items()};audits=[];totalmaps=0;begun=time.monotonic()
def frac(r):return Fraction(int(r['numerator']),int(r['denominator']))
for q in queries:
    qid=q['query_id'];t=truth[qid];words=[selected[i]['text'] for i in range(q['window_start'],q['window_start']+24)];text=''.join(words);book=books[q['window_start']];withheld=set(ranked if q['withheld_K']=='ALL' else ranked[:q['withheld_K']]);units=[book['LIT:'+c] for c in text];teacher={book['LIT:'+c]:dict(kind='LITERAL',text=c) for c in set(text)};domains={u:([a] if a['text'] not in withheld else [dict(kind='LITERAL',text=c) for c in sorted(withheld)]) for u,a in sorted(teacher.items())};request=dict(units=units,domains=domains,eligible=alphabet,literal_values_distinct=True,gap_positions=list(range(3,len(units),3)));assert request==q['solver_request'];assert teacher==t['teacher_observed_key'] and text==t['projected_stream'] and words==t['original_words'];assert sorted(withheld)==t['withheld_letters'];assert [domains[u].index(teacher[u]) for u in sorted(domains)]==t['teacher_assignment_indices'];cuts=[];n=0
    for w in words:n+=len(w);cuts.append(n)
    assert cuts==t['original_word_boundaries'];unknown=sum(a['text'] in withheld for a in teacher.values());count=factorial(len(withheld))//factorial(len(withheld)-unknown) if unknown else 1;assert count==q['map_space_count'];folder=Path('results/E695/v1/PREDICTIONS')/qid;p=load(folder/'summary.json');assert count==p['total_observed_maps']
    if count>cfg['max_maps_per_condition']:
        assert p['status']=='NOT_RUN_COMBINATORIAL_BUDGET' and p['maps_scored']==0 and not list(folder.glob('batch*'))
        for name in models:assert evaluations[qid,name]['status']==p['status'] and not evaluations[qid,name]['global_preference_evaluated']
        audits.append(dict(query_id=qid,status=p['status'],independent_count=count,budget_refusal_verified=True));continue
    assert p['status']=='COMPLETE';independent=iter(independent_injections(request));before=time.monotonic();seen=0;best={};tops={};toptexts={};greater=Counter();equal=Counter();teacher_index=None;teacher_scores={name:prior.score(text) for name,prior in priors.items()};winning_records={name:[] for name in models}
    for batch in p['batches']:
        assert batch['first_map']==seen
        for r in read(batch['path']):
            other=next(independent);assert r['map_index']==seen and r['assignment_indices']==other['assignment_indices'] and r['projected_text']==other['projected_text'];seen+=1
            if other['observed_key']==teacher:teacher_index=r['map_index']
            for name,prior in priors.items():
                value=prior.score(other['projected_text']);assert value==frac(r['scores'][name]);greater[name]+=int(value>teacher_scores[name]);equal[name]+=int(value==teacher_scores[name]);candidate=dict(query_id=qid,model=name,map_index=r['map_index'],observed_key=other['observed_key'],projected_text=other['projected_text'],teacher_observed_map=other['observed_key']==teacher,teacher_letterstream=other['projected_text']==text,score=r['scores'][name],global_optimum=True)
                if name not in best or value>best[name]:best[name]=value;tops[name]=[r['map_index']];toptexts[name]={other['projected_text']};winning_records[name]=[candidate]
                elif value==best[name]:tops[name].append(r['map_index']);toptexts[name].add(other['projected_text']);winning_records[name].append(candidate)
    assert next(independent,None) is None and seen==count==p['maps_scored'] and teacher_index is not None;totalmaps+=seen
    for name in models:
        assert frac(p['models'][name]['best_score'])==best[name] and p['models'][name]['top_map_indices']==tops[name] and p['models'][name]['distinct_top_strings']==len(toptexts[name]);e=evaluations[qid,name];assert frac(e['teacher_score'])==teacher_scores[name];assert e['maps_with_greater_teacher_score']==greater[name] and e['maps_with_equal_teacher_score']==equal[name];assert e['teacher_rank_interval']==[greater[name]+1,greater[name]+equal[name]] and e['teacher_map_found_index']==teacher_index;assert e['unique_true_key_preference']==(tops[name]==[teacher_index]);assert e['unique_true_letterstream_preference']==(toptexts[name]=={text});assert e['teacher_is_top']==(teacher_index in tops[name]);assert e['top_map_indices']==tops[name] and e['top_wrong_maps']==len(tops[name])-int(teacher_index in tops[name]);assert e['withheld_observed_symbols']==unknown and e['known_observed_literal_symbols']==len(teacher)-unknown;expected_winners.extend(winning_records[name])
    audits.append(dict(query_id=qid,status=p['status'],source_encoder_domains_roundtrip_verified=True,every_candidate_and_both_scores_verified=True,all_best_ties_teacher_ranks_and_errors_verified=True,maps=seen,seconds=time.monotonic()-before));print(dict(query=qid,audit='PASS',maps=seen,seconds=round(time.monotonic()-before,2)),flush=True)
actual_winners=load('results/E695/v1/EVALUATION/all_top_map_and_string_classes.json');key=lambda r:(r['query_id'],r['model'],r['map_index']);assert sorted(expected_winners,key=key)==sorted(actual_winners,key=key);summary=load('results/E695/v1/EVALUATION/summary.json');assert summary['status_counts']==dict(Counter(r['status'] for r in evalrows))
for name in models:
    assert summary['unique_true_preferences_by_model'][name]==sum(r.get('unique_true_key_preference',False) for r in evalrows if r['model']==name);assert summary['unique_true_withheld_preferences_by_model'][name]==sum(r.get('unique_true_key_preference',False) and r['withheld_K']!=0 for r in evalrows if r['model']==name);assert summary['wrong_top_maps_by_model'][name]==sum(r.get('top_wrong_maps',0) for r in evalrows if r['model']==name)
out=Path('results/E695/v1/AUDIT');out.mkdir(parents=True,exist_ok=False);dump(out/'all_condition_audits.json',audits);dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,conditions=len(audits),complete_maps_independently_verified=totalmaps,exact_scores_verified=2*totalmaps,source_models_codebooks_domains_verified=True,all_preferences_teacher_ranks_and_unrun_conditions_verified=True,seconds=time.monotonic()-begun));print(load(out/'summary.json'))
