from pathlib import Path
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.constructed_stream_control import construct_control
from src.statistics.anchored_literal_prior import map_space
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze','models_freeze']:verify_bindings(load('data/metadata/E695_'+n+'.json')['bindings'])
cfg=load('data/metadata/E695_preregistration.json');d=load('results/E695/v1/MODELS/design.json');wanted={i for s in cfg['window_starts'] for i in range(s,s+24)};selected={};skipped=0
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for i,line in enumerate(f):
        if i in wanted:r=json.loads(line);assert r['accepted_sequence_index']==i;selected[i]=r
        else:skipped+=1
        if i==max(wanted):break
assert set(selected)==wanted;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();windows=[];requests=[];truths=[]
for start in cfg['window_starts']:
    source=[selected[i] for i in range(start,start+24)];words=[]
    for r in source:
        p=r['projection'];assert p['raw_text']==p['projected_word']==raw[p['source_start_byte']:p['source_end_byte']].decode('utf8');words.append(p['projected_word'])
    unseen=sorted(set(''.join(words))-set(d['alphabet']));windows.append(dict(window_start=start,source_records=source,unseen_characters=unseen));book=next(b['symbol_by_action'] for b in d['codebooks'] if b['window_start']==start)
    for k in cfg['withheld_K']:
        qid=f'W{start}_K{k}';meta=dict(query_id=qid,window_start=start,withheld_K=k,strong_oracle_anchors=True,source_role='CONSTRUCTED_EXPOSED_DEVELOPMENT')
        if unseen:requests.append(dict(**meta,status='NOT_READY_UNSEEN_LETTER',unseen_characters=unseen));truths.append(dict(query_id=qid,original_words=words));continue
        withheld=d['withholding_order'] if k=='ALL' else d['withholding_order'][:k];q,t=construct_control(words,d['alphabet'],book,'LITERAL_ONLY',withheld);space=map_space(q);requests.append(dict(**meta,status='READY',map_space_count=space['maps'],solver_request=q));truths.append(dict(query_id=qid,**t))
out=Path('results/E695/v1/INPUT');out.mkdir(parents=True,exist_ok=False);savegz(out/'requests.jsonl.gz',requests);savegz(out/'truth_only.jsonl.gz',truths);dump(out/'raw_source_windows.json',windows);dump(out/'preparation_receipt.json',dict(queries=len(requests),selected_word_records=len(selected),other_word_rows_skipped_unparsed=skipped,models_and_books_frozen_before_new_windows=True,source_raw_bytes_verified=True));print([dict(query=q['query_id'],status=q['status'],map_count=q.get('map_space_count')) for q in requests])
