from pathlib import Path
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.constructed_stream_control import construct_control
for n in ['preregistration','code_freeze','books_freeze']:verify_bindings(load('data/metadata/E697_'+n+'.json')['bindings'])
cfg=load('data/metadata/E697_preregistration.json');design=load('results/E697/v1/DESIGN/private_codebooks.json');wanted={i for start in cfg['window_starts'] for i in range(start,start+max(cfg['word_lengths']))};selected={};skipped=0
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for i,line in enumerate(f):
        if i in wanted:r=json.loads(line);assert r['accepted_sequence_index']==i;selected[i]=r
        else:skipped+=1
        if i==max(wanted):break
assert set(selected)==wanted;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();windows=[];queries=[];truths=[]
for start in cfg['window_starts']:
    book=next(b['symbol_by_action'] for b in design['codebooks'] if b['window_start']==start)
    for length in cfg['word_lengths']:
        records=[selected[i] for i in range(start,start+length)];words=[]
        for r in records:
            p=r['projection'];assert p['raw_text']==p['projected_word']==raw[p['source_start_byte']:p['source_end_byte']].decode('utf8');words.append(p['projected_word'])
        unseen=sorted(set(''.join(words))-set(design['alphabet']));qid=f'W{start}_N{length}';meta=dict(query_id=qid,query_ordinal=len(queries),window_start=start,word_count=length,no_supplied_key_mappings=True,explicit_model_alphabet=True);windows.append(dict(query_id=qid,source_records=records,unseen_characters=unseen))
        if unseen:queries.append(dict(**meta,status='NOT_READY_UNSEEN_LETTER'));truths.append(dict(query_id=qid,original_words=words));continue
        encoded,truth=construct_control(words,design['alphabet'],book,'LITERAL_ONLY',design['alphabet']);queries.append(dict(**meta,status='READY',search_request=dict(units=encoded['units'],alphabet=design['alphabet'])));truths.append(dict(query_id=qid,**truth))
out=Path('results/E697/v1/INPUT');out.mkdir(parents=True,exist_ok=False);savegz(out/'requests.jsonl.gz',queries);savegz(out/'truth_only.jsonl.gz',truths);dump(out/'raw_source_windows.json',windows);dump(out/'preparation_receipt.json',dict(queries=len(queries),unique_selected_word_rows=len(selected),other_rows_skipped_unparsed=skipped,codebooks_frozen_before_probe_values=True,no_supplied_key_mappings=True,raw_source_bytes_verified=True));print([dict(query=q['query_id'],status=q['status'],cipher_characters=len(q.get('search_request',{}).get('units',[])),observed_units=len(set(q.get('search_request',{}).get('units',[])))) for q in queries])
