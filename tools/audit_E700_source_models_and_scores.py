from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from datetime import datetime,timezone
import sys,gzip,json,random,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E700_fraction_grid_oracle import FractionGridOracle
from tools.E695_independent_literal_oracle import IndependentPrior
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','oracle_code_freeze','oracle_output_freeze','transfer_code_freeze','neighbor_freeze','models_freeze','input_freeze','prediction_freeze','evaluation_code_freeze','evaluation_output_freeze']:verify_bindings(load('data/metadata/E700_'+n+'.json')['bindings'])
cfg=load('data/metadata/E700_preregistration.json');design=load('results/E700/v1/MODELS/design.json');alphabet=design['alphabet'];models=load('results/E700/v1/MODELS/frozen_models.json');assert models['BASE_CONTINUOUS_M2']==load('results/E695/v1/MODELS/frozen_models.json')['M2'];wanted={i for start in cfg['window_starts'] for i in range(start,start+240)};selected={};training=[];ordinal=0;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes()
with gzip.open('results/E651/v1/SOURCE/all_spans.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        s=json.loads(line)
        if s['kind']!='WORD':continue
        if ordinal<20000:training.append(s['text'])
        if ordinal in wanted:assert raw[s['start_byte']:s['end_byte']].decode('utf8')==s['text'];selected[ordinal]=s
        ordinal+=1
        if ordinal>max(wanted):break
assert len(training)==20000 and len(selected)==480;assert sorted(set(''.join(training)))==alphabet
for name,separator in [('BASE_CONTINUOUS_M2',''),('WORD_SPACE_M2',' ')]:
    strings=[separator.join(training[i:i+24]) for i in range(0,20000,24)];counts=defaultdict(Counter)
    for s in strings:
        history=['<BOS>','<BOS>']
        for c in list(s)+['<EOS>']:counts[tuple(history[-2:])][c]+=1;history.append(c)
    outcomes=sorted(set(''.join(strings)))+['<EOS>','<UNK>'];expected=dict(schema='EXACT_CHARACTER_PRIOR_V1',order=2,pseudocount=[1,10],alphabet=outcomes,bos='<BOS>',eos='<EOS>',unk='<UNK>',training_lines=len(strings),training_characters=sum(map(len,strings)),context_counts=[dict(context=list(ctx),outcomes=[[c,n] for c,n in sorted(v.items())],total=sum(v.values())) for ctx,v in sorted(counts.items())],no_probe_or_language_identification_claim=True);assert expected==models[name]
    if separator==' ':assert strings==load('results/E700/v1/MODELS/word_space_training_strings.json')
rng=random.Random(700);books={}
for wi,start in enumerate(cfg['window_starts']):
    tokens=['LIT:'+c for c in alphabet]+['NULL','COPY'];labels=[f'W{wi}_S{i:02d}' for i in range(len(tokens))];rng.shuffle(labels);books[start]=dict(zip(tokens,labels,strict=True));assert next(b['symbol_by_action'] for b in design['codebooks'] if b['window_start']==start)==books[start]
queries=read('results/E700/v1/INPUT/candidate_text_requests.jsonl.gz');truth={r['query_id']:r for r in read('results/E700/v1/INPUT/truth_only_keys_and_source.jsonl.gz')};sourcewindows={r['query_id']:r for r in load('results/E700/v1/INPUT/raw_source_windows.json')};evalrows=load('results/E700/v1/EVALUATION/all_model_window_outcomes.json');evaluations={(r['query_id'],r.get('model')):r for r in evalrows};base=IndependentPrior(models['BASE_CONTINUOUS_M2']);space=FractionGridOracle(models['WORD_SPACE_M2']);begun=time.monotonic();audits=[];total=0;out=Path('results/E700/v1/AUDIT');out.mkdir(parents=True,exist_ok=False)
frac=lambda r:Fraction(int(r['numerator']),int(r['denominator']))
def ends(r):
    factor=Fraction(2**r['binary_exponent']) if r['binary_exponent']>=0 else Fraction(1,2**(-r['binary_exponent']));return r['lower_integer']*factor,r['upper_integer']*factor
for q in queries:
    qid=q['query_id'];t=truth[qid];source=[selected[i] for i in range(q['window_start'],q['window_start']+q['word_count'])];words=[s['text'] for s in source];text=''.join(words);assert words==t['original_words'] and text==t['projected_stream'];columns=sorted(books[q['window_start']]['LIT:'+c] for c in set(text));teacher=tuple(alphabet.index(next(c for c in set(text) if books[q['window_start']]['LIT:'+c]==u)) for u in columns);assert columns==t['observed_columns'] and list(teacher)==t['teacher_key_indices'];neighbor_set=set()
    for i in range(len(teacher)):
        for value in range(len(alphabet)):
            candidate=list(teacher);occupied={v:j for j,v in enumerate(teacher)}
            if value in occupied:candidate[occupied[value]]=teacher[i]
            candidate[i]=value;key=tuple(candidate)
            if key!=teacher:neighbor_set.add(key)
    keys=[teacher,*sorted(neighbor_set)];assert len(neighbor_set)==t['neighbor_count'];random.Random(700000+q['query_ordinal']).shuffle(keys);assert len(keys)==len(q['candidates'])==len(t['candidate_keys']);units=[books[q['window_start']]['LIT:'+c] for c in text]
    for ci,(key,item,tr) in enumerate(zip(keys,q['candidates'],t['candidate_keys'],strict=True)):
        cid=f'C{ci:04d}';mapping={u:alphabet[key[i]] for i,u in enumerate(columns)};assert item==dict(candidate_id=cid,letterstream=''.join(mapping[u] for u in units));assert tr==dict(candidate_id=cid,key_indices=list(key))
        if key==teacher:assert cid==t['teacher_candidate_id']
    for saved,s in zip(sourcewindows[qid]['source_records'],source,strict=True):
        p=saved['projection'];assert saved['source_span_index']==s['index'] and (p['raw_text'],p['projected_word'],p['source_start_byte'],p['source_end_byte'])==(s['text'],s['text'],s['start_byte'],s['end_byte'])
    cuts=[];n=0
    for w in words:n+=len(w);cuts.append(n)
    assert cuts==t['original_word_boundaries']
    with gzip.open('results/E700/v1/PREDICTIONS/'+qid+'.json.gz','rt',encoding='utf8') as f:p=json.load(f)
    assert p['status']=='COMPLETE' and len(p['candidate_scores'])==len(keys);scores={};before=time.monotonic()
    for item,s in zip(q['candidates'],p['candidate_scores'],strict=True):
        assert item['candidate_id']==s['candidate_id'];value=base.score(item['letterstream']);assert value==frac(s['BASE_CONTINUOUS_M2_probability']);bound=space.bound(item['letterstream'],256);assert bound==s['WORD_SPACE_M2_interval'];scores[item['candidate_id']]=(value,bound);total+=1
    teacher_score,teacher_bound=scores[t['teacher_candidate_id']]
    for name in models:
        groups=dict(GT=[],LT=[],EQ=[],UNRESOLVED_OVERLAP=[])
        for cid,(value,bound) in scores.items():
            if cid==t['teacher_candidate_id']:continue
            if name=='BASE_CONTINUOUS_M2':relation='GT' if value>teacher_score else 'LT' if value<teacher_score else 'EQ'
            else:
                lo,hi=ends(bound);tl,th=ends(teacher_bound);relation='GT' if lo>th else 'LT' if hi<tl else 'UNRESOLVED_OVERLAP'
            groups[relation].append(cid)
        e=evaluations[qid,name]
        for relation,field in [('GT','strictly_better_neighbor_ids'),('LT','strictly_worse_neighbor_ids'),('EQ','exact_equal_neighbor_ids'),('UNRESOLVED_OVERLAP','unresolved_overlap_neighbor_ids')]:assert groups[relation]==e[field]
        assert e['teacher_strict_local_maximum']==(len(groups['LT'])==len(neighbor_set));assert e['teacher_not_global_maximum_proved']==bool(groups['GT']);assert e['observed_mappings']==len(columns) and e['source_characters']==len(text)
    audit=dict(query_id=qid,all_source_models_codebooks_neighbor_keys_order_and_texts_verified=True,all_BASE_exact_and_WORD_SPACE_interval_scores_verified=True,all_evaluations_verified=True,candidates=len(scores),seconds=time.monotonic()-before);dump(out/(qid+'.json'),audit);audits.append(audit);print(dict(query=qid,audit='PASS',candidates=len(scores),seconds=round(time.monotonic()-before,2)),flush=True)
summary=load('results/E700/v1/EVALUATION/summary.json')
for name in models:
    group=[r for r in evalrows if r.get('model')==name];expected=dict(strictly_better_neighbor_witnesses=sum(r['strictly_better'] for r in group),exact_equal_neighbors=sum(r['exact_equal'] for r in group),unresolved_overlaps=sum(r['unresolved_overlap'] for r in group),strict_local_maximum_conditions=sum(r['teacher_strict_local_maximum'] for r in group),teacher_not_global_maximum_conditions=sum(r['teacher_not_global_maximum_proved'] for r in group));assert expected==summary['by_model'][name]
dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=len(audits)==4,queries=len(audits),candidate_scores_independently_verified=total,training_source_and_models_rebuilt=True,all_teacher_neighborhoods_and_shuffles_verified=True,all_exact_BASE_scores_and_WORD_SPACE_interval_endpoints_equal=True,all_evaluations_verified=True,seconds=time.monotonic()-begun));print(load(out/'summary.json'))
