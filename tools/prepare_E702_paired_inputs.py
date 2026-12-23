from pathlib import Path
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.constructed_stream_control import construct_control
for n in ['preregistration','code_freeze','books_freeze']:verify_bindings(load('data/metadata/E702_'+n+'.json')['bindings'])
cfg=load('data/metadata/E702_preregistration.json');d=load('results/E702/v1/DESIGN/private_codebooks.json');wanted={i for start in cfg['window_starts'] for i in range(start,start+240)};selected={};skipped=0
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for i,line in enumerate(f):
        if i in wanted:r=json.loads(line);assert r['accepted_sequence_index']==i;selected[i]=r
        else:skipped+=1
        if i==max(wanted):break
assert set(selected)==wanted;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();queries=[];truths=[];windows=[]
for wi,start in enumerate(cfg['window_starts']):
    wid=f'W{start}';records=[selected[i] for i in range(start,start+240)];words=[]
    for r in records:
        p=r['projection'];assert p['raw_text']==p['projected_word']==raw[p['source_start_byte']:p['source_end_byte']].decode('utf8');words.append(p['projected_word'])
    unseen=sorted(set(''.join(words))-set(d['alphabet']));windows.append(dict(window_id=wid,source_records=records,unseen_characters=unseen));book=next(b['symbol_by_action'] for b in d['codebooks'] if b['window_start']==start)
    if unseen:
        truths.append(dict(window_id=wid,original_words=words,unseen_characters=unseen))
        for name in cfg['model_order']:queries.append(dict(query_id=wid+'_'+name,window_id=wid,window_start=start,model_name=name,optimizer_seed=702000+wi,status='NOT_READY_UNSEEN_LETTER'))
        continue
    encoded,t=construct_control(words,d['alphabet'],book,'LITERAL_ONLY',d['alphabet']);truths.append(dict(window_id=wid,**t))
    for name in cfg['model_order']:queries.append(dict(query_id=wid+'_'+name,window_id=wid,window_start=start,model_name=name,optimizer_seed=702000+wi,status='READY',search_request=dict(units=encoded['units'],alphabet=d['alphabet'])))
out=Path('results/E702/v1/INPUT');out.mkdir(parents=True,exist_ok=False);savegz(out/'requests.jsonl.gz',queries);savegz(out/'truth_only.jsonl.gz',truths);dump(out/'raw_source_windows.json',windows);dump(out/'preparation_receipt.json',dict(queries=len(queries),unique_selected_words=len(selected),other_rows_skipped_without_json_parse=skipped,private_books_frozen_before_new_values=True,paired_models_seeds_units=True,no_supplied_key_entries=True));print([dict(query=q['query_id'],status=q['status'],characters=len(q.get('search_request',{}).get('units',[])),observed_units=len(set(q.get('search_request',{}).get('units',[])))) for q in queries])
