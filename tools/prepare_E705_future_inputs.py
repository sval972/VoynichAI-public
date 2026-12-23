from pathlib import Path
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.constructed_stream_control import construct_control
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze','keysets_freeze']:verify_bindings(load('data/metadata/E705_'+n+'.json')['bindings'])
cfg=load('data/metadata/E705_preregistration.json');keysets=load('results/E705/v1/KEYSETS/frozen_learned_keysets.json');books=load('results/E702/v1/DESIGN/private_codebooks.json');alphabet=books['alphabet'];wanted={i for start in cfg['future_window_starts'] for i in range(start,start+240)};selected={};skipped=0
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for i,line in enumerate(f):
        if i in wanted:r=json.loads(line);assert r['accepted_sequence_index']==i;selected[i]=r
        else:skipped+=1
        if i==max(wanted):break
assert set(selected)==wanted;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();requests=[];truths=[]
for start in cfg['future_window_starts']:
    wid=f'F{start}';source=[selected[i] for i in range(start,start+240)];words=[];cuts=[];n=0
    for r in source:
        p=r['projection'];assert p['raw_text']==p['projected_word']==raw[p['source_start_byte']:p['source_end_byte']].decode('utf8');words.append(p['projected_word']);n+=len(words[-1]);cuts.append(n)
    text=''.join(words);unseen=sorted(set(text)-set(alphabet));encodings={}
    if not unseen:
        for discovery in cfg['discovery_starts']:
            book=next(b['symbol_by_action'] for b in books['codebooks'] if b['window_start']==discovery);encoded,encoder_truth=construct_control(words,alphabet,book,'LITERAL_ONLY',alphabet);encodings[discovery]=(encoded['units'],encoder_truth)
    truths.append(dict(future_window_id=wid,future_start=start,original_words=words,reference_cuts=cuts,projected_stream=text,source_records=source,unseen_characters=unseen,encoder_truth_by_discovery={str(d):t for d,(_,t) in encodings.items()}))
    for keyset in keysets:
        for mode in cfg['modes']:
            qid=wid+'_'+keyset['keyset_id']+'_'+mode;meta=dict(query_id=qid,future_window_id=wid,future_start=start,keyset_id=keyset['keyset_id'],discovery_window_id=keyset['discovery_window_id'],discovery_start=keyset['discovery_start'],model_name=keyset['model_name'],mode=mode)
            requests.append(dict(**meta,status='NOT_READY_UNSEEN_LETTER',units=[]) if unseen else dict(**meta,status='READY',units=encodings[keyset['discovery_start']][0]))
assert len(requests)==16;out=Path('results/E705/v1/INPUT');out.mkdir(parents=True,exist_ok=False);savegz(out/'forecast_requests.jsonl.gz',requests);savegz(out/'future_truth_only.jsonl.gz',truths);dump(out/'preparation_receipt.json',dict(queries=len(requests),future_windows=2,selected_word_records=len(selected),other_rows_skipped_without_json_parse=skipped,keysets_frozen_before_future_values=True,private_E702_books_unchanged=True,source_labels_separate=True));print([dict(window=t['future_window_id'],characters=len(t['projected_stream']),unseen=t['unseen_characters']) for t in truths])
