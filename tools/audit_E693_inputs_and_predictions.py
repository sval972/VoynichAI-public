from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
import sys,gzip,json,random,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E626_independent_literals import read
from tools.E693_word_position_oracle import check_against_result,segmentation_count
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','exact_count_adapter_binding','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze','design_freeze','input_freeze','prediction_freeze','evaluation_code_freeze','evaluation_output_freeze']:verify_bindings(load('data/metadata/E693_'+n+'.json')['bindings'])
cfg=load('data/metadata/E693_preregistration.json');design=load('results/E693/v1/DESIGN/design.json');vocab=load('results/E693/v1/INPUT/vocabularies.json');queries=read('results/E693/v1/INPUT/requests.jsonl.gz');truth={q['query_id']:q for q in read('results/E693/v1/INPUT/truth_only.jsonl.gz')};outcomes={r['query_id']:r for r in load('results/E693/v1/EVALUATION/all_query_outcomes.json')};raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();selected={};counts=Counter();letters=Counter();ordinal=0;wanted={i for start in cfg['window_starts'] for i in range(start,start+24)}
# Independent lossless raw-span index, rather than the producer's projected-word ledger.
with gzip.open('results/E651/v1/SOURCE/all_spans.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        span=json.loads(line)
        if span['kind']!='WORD':continue
        if ordinal<20000:counts[span['text']]+=1;letters.update(span['text'])
        if ordinal in wanted:
            assert raw[span['start_byte']:span['end_byte']].decode('utf8')==span['text'];selected[ordinal]=span
        ordinal+=1
        if ordinal>max(wanted):break
assert dict(sorted(counts.items()))==design['word_counts'] and dict(sorted(letters.items()))==design['letter_counts'];assert sorted(counts)==vocab['DESIGN']==design['words'];alphabet=sorted(letters);order=sorted(letters,key=lambda c:(-letters[c],c));assert alphabet==design['alphabet'] and order==design['withholding_order'];assert len(selected)==48
assert sorted({r['word'] for r in read('results/E653/v1/SOURCE/full_development_vocabulary.jsonl.gz')})==vocab['FULL_ORACLE']
books={};rng=random.Random(693)
for wi,start in enumerate(cfg['window_starts']):
    for mi,mode in enumerate(cfg['mechanisms']):
        actions=['LIT:'+c for c in alphabet]+['NULL','COPY'];labels=[f'W{wi}M{mi}_U{i:02d}' for i in range(len(actions))];rng.shuffle(labels);book=dict(zip(actions,labels,strict=True));books[start,mode]=book;assert next(b['symbol_by_action'] for b in design['codebooks'] if b['window_start']==start and b['mechanism']==mode)==book
source_windows=load('results/E693/v1/INPUT/selected_raw_word_windows.json')
for w in source_windows:
    for i,p in enumerate(w['word_records']):
        span=selected[w['window_start']+i];assert p['source_span_index']==span['index'];p=p['projection'];assert (p['raw_text'],p['projected_word'],p['source_start_byte'],p['source_end_byte'])==(span['text'],span['text'],span['start_byte'],span['end_byte'])
audits=[];begun=time.monotonic()
for q in queries:
    qid=q['query_id'];assert q['status']=='READY';t=truth[qid];words=[selected[i]['text'] for i in range(q['window_start'],q['window_start']+24)];text=''.join(words);assert words==t['original_words'] and text==t['projected_stream'];assert set(text)<=set(alphabet);book=books[q['window_start'],q['mechanism']];withheld=set(order if q['withheld_K']=='ALL' else order[:q['withheld_K']]);assert sorted(withheld)==t['withheld_letters'];units=[];teacher={};steps=[];memory=None
    for i,c in enumerate(text):
        token='COPY' if q['mechanism']=='LITERAL_NULL_COPY' and memory==c else 'LIT:'+c;action={'kind':'COPY'} if token=='COPY' else {'kind':'LITERAL','text':c};u=book[token];units.append(u);teacher[u]=action;steps.append(dict(encoded_position=len(units)-1,source_character_index=i,action_token=token,teacher_action=action));memory=c
        if q['mechanism']!='LITERAL_ONLY' and (i+1)%4==0:
            u=book['NULL'];units.append(u);teacher[u]={'kind':'NULL'};steps.append(dict(encoded_position=len(units)-1,source_character_index=None,after_source_character_index=i,action_token='NULL',teacher_action={'kind':'NULL'}))
    pool=[{'kind':'LITERAL','text':c} for c in sorted(withheld)]+([{'kind':'NULL'}] if q['mechanism']!='LITERAL_ONLY' else [])+([{'kind':'COPY'}] if q['mechanism']=='LITERAL_NULL_COPY' else []);domains={u:([a] if a['kind']=='LITERAL' and a['text'] not in withheld else pool) for u,a in sorted(teacher.items())};request=dict(units=units,domains=domains,eligible=alphabet,literal_values_distinct=True,gap_positions=list(range(3,len(units),3)));assert request==q['solver_request'];assert teacher==t['teacher_observed_key'] and steps==t['encoding_steps'];cuts=[];length=0
    for w in words:length+=len(w);cuts.append(length)
    assert cuts==t['original_word_boundaries'];assert [domains[u].index(teacher[u]) for u in sorted(domains)]==t['teacher_assignment_indices'];decoded=[];mem=None
    for u in units:
        a=teacher[u];emission=a.get('text','') if a['kind']!='COPY' else mem;assert emission is not None;decoded.append(emission)
        if emission:mem=emission[-1]
    assert ''.join(decoded)==text
    e=outcomes[qid]
    if e['status']=='UNPROCESSED_PHASE':audits.append(dict(query_id=qid,input_verified=True,unprocessed=True));continue
    with gzip.open(Path('results/E693/v1/PREDICTIONS')/(qid+'.json.gz'),'rt',encoding='utf8') as f:p=json.load(f)['result']
    before=time.monotonic();independent=check_against_result(dict(request,words=vocab[q['lexicon']]),p);ws=set(vocab[q['lexicon']]);tc=segmentation_count(text,ws,sorted({len(w) for w in ws}));teacher_keys=[j for j,k in enumerate(independent['compatible_keys']) if k['observed_key']==teacher];true_stream=[j for j,k in enumerate(independent['compatible_keys']) if k['projected_text']==text];assert tc==e['teacher_stream_segmentation_count'];assert teacher_keys==e['teacher_observed_key_indices'] and true_stream==e['true_letterstream_key_indices'];assert all(w in ws for w in words)==e['intended_word_cuts_admitted'];assert sum(w in ws for w in words)==e['covered_original_word_occurrences'];assert p['compatible_observed_maps']==len(independent['compatible_keys'])==e['compatible_observed_maps'];assert p['distinct_projected_strings']==len({k['projected_text'] for k in independent['compatible_keys']})==e['distinct_projected_strings'];assert e['unique_teacher_key_recovery']==(p['status']=='COMPLETE' and len(independent['compatible_keys'])==1 and len(teacher_keys)==1);assert e['unique_true_letterstream']==(p['status']=='COMPLETE' and len({k['projected_text'] for k in independent['compatible_keys']})==1 and bool(true_stream));assert e['wrong_observed_maps']==len(independent['compatible_keys'])-len(teacher_keys) and e['wrong_letterstream_maps']==len(independent['compatible_keys'])-len(true_stream);assert e['aligned_compatible_maps']==sum(k['aligned_gap_comparator'] for k in independent['compatible_keys'])
    audits.append(dict(query_id=qid,input_source_rawbytes_domains_encoder_verified=True,independent_prefix_replay=True,status=p['status'],all_nodes_prunes_maps_frontiers_and_segmentation_equal=True,seconds=time.monotonic()-before));print(dict(query=qid,audit='PASS',seconds=round(time.monotonic()-before,3)),flush=True)
assert len(audits)==48
summary=load('results/E693/v1/EVALUATION/summary.json');rows=list(outcomes.values());processed=[r for r in rows if 'compatible_observed_maps' in r];assert summary['status_counts']==dict(Counter(r['status'] for r in rows));assert summary['unique_teacher_key_recoveries']==sum(r['unique_teacher_key_recovery'] for r in processed);assert summary['unique_true_letterstreams']==sum(r['unique_true_letterstream'] for r in processed)
out=Path('results/E693/v1/AUDIT');out.mkdir(parents=True,exist_ok=False);dump(out/'all_query_independent_audits.json',audits);dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,queries=len(audits),independent_design_raw_span_reconstruction=True,source_word_bytes_and_original_cuts_verified=True,seeded_codebooks_encoder_domains_teacher_roundtrip_verified=True,all_search_results_and_full_capped_frontiers_independently_replayed=True,all_evaluations_verified=True,seconds=time.monotonic()-begun));print(load(out/'summary.json'))
