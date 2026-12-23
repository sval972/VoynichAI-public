from pathlib import Path
import sys,gzip,json,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.constructed_stream_control import construct_control
from src.statistics.teacher_key_neighbors import one_move_neighbors
for n in ['preregistration','oracle_code_freeze','oracle_output_freeze','transfer_code_freeze','neighbor_freeze','models_freeze']:verify_bindings(load('data/metadata/E700_'+n+'.json')['bindings'])
cfg=load('data/metadata/E700_preregistration.json');d=load('results/E700/v1/MODELS/design.json');wanted={i for start in cfg['window_starts'] for i in range(start,start+240)};selected={};skipped=0
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for i,line in enumerate(f):
        if i in wanted:r=json.loads(line);assert r['accepted_sequence_index']==i;selected[i]=r
        else:skipped+=1
        if i==max(wanted):break
assert set(selected)==wanted;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();queries=[];truths=[];windows=[]
for start in cfg['window_starts']:
    book=next(b['symbol_by_action'] for b in d['codebooks'] if b['window_start']==start)
    for length in cfg['word_lengths']:
        qid=f'W{start}_N{length}';ordinal=len(queries);records=[selected[i] for i in range(start,start+length)];words=[]
        for r in records:
            p=r['projection'];assert p['raw_text']==p['projected_word']==raw[p['source_start_byte']:p['source_end_byte']].decode('utf8');words.append(p['projected_word'])
        unseen=sorted(set(''.join(words))-set(d['alphabet']));windows.append(dict(query_id=qid,source_records=records,unseen_characters=unseen));meta=dict(query_id=qid,query_ordinal=ordinal,window_start=start,word_count=length)
        if unseen:queries.append(dict(**meta,status='NOT_READY_UNSEEN_LETTER',candidates=[]));truths.append(dict(query_id=qid,original_words=words,unseen_characters=unseen));continue
        encoded,t=construct_control(words,d['alphabet'],book,'LITERAL_ONLY',d['alphabet']);columns=sorted(t['teacher_observed_key']);teacher=tuple(d['alphabet'].index(t['teacher_observed_key'][u]['text']) for u in columns);neighbors=one_move_neighbors(teacher,len(d['alphabet']));assert len(neighbors)<=630;keys=[teacher,*neighbors];random.Random(700000+ordinal).shuffle(keys);items=[];keyrows=[];teacher_id=None
        for ci,key in enumerate(keys):
            cid=f'C{ci:04d}';mapping={u:d['alphabet'][key[i]] for i,u in enumerate(columns)};items.append(dict(candidate_id=cid,letterstream=''.join(mapping[u] for u in encoded['units'])));keyrows.append(dict(candidate_id=cid,key_indices=list(key)))
            if key==teacher:teacher_id=cid
        queries.append(dict(**meta,status='READY',candidates=items));truths.append(dict(query_id=qid,**t,observed_columns=columns,teacher_key_indices=list(teacher),teacher_candidate_id=teacher_id,candidate_keys=keyrows,neighbor_count=len(neighbors)))
out=Path('results/E700/v1/INPUT');out.mkdir(parents=True,exist_ok=False);savegz(out/'candidate_text_requests.jsonl.gz',queries);savegz(out/'truth_only_keys_and_source.jsonl.gz',truths);dump(out/'raw_source_windows.json',windows);dump(out/'preparation_receipt.json',dict(queries=len(queries),unique_selected_word_rows=len(selected),other_rows_skipped_without_json_parse=skipped,models_and_codebooks_frozen_before_selected_values=True,oracle_teacher_neighborhood_not_key_recovery=True,truth_labels_separate_from_score_requests=True));print([dict(query=q['query_id'],status=q['status'],candidates=len(q['candidates']),letter_length=len(q['candidates'][0]['letterstream']) if q['candidates'] else None) for q in queries])
