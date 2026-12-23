from pathlib import Path
from datetime import datetime,timezone
import sys,json,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.constructed_stream_control import construct_control
for n in ['preregistration','exact_count_adapter_binding','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze','design_freeze']:verify_bindings(load('data/metadata/E693_'+n+'.json')['bindings'])
cfg=load('data/metadata/E693_preregistration.json');design=load('results/E693/v1/DESIGN/design.json');selected={};wanted={i for s in cfg['window_starts'] for i in range(s,s+cfg['window_words'])};skipped=0
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for ordinal,line in enumerate(f):
        if ordinal in wanted:
            row=json.loads(line);assert row['accepted_sequence_index']==ordinal;selected[ordinal]=row
        else:skipped+=1
        if ordinal==max(wanted):break
assert set(selected)==wanted
with gzip.open('results/E653/v1/SOURCE/full_development_vocabulary.jsonl.gz','rt',encoding='utf8') as f:full=sorted({json.loads(line)['word'] for line in f})
assert len(full)==36948
raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();windows=[];requests=[];truths=[]
for start in cfg['window_starts']:
    source=[selected[i] for i in range(start,start+cfg['window_words'])];words=[]
    for row in source:
        p=row['projection'];assert p['status']=='ACCEPTED' and p['raw_text']==p['projected_word'];assert raw[p['source_start_byte']:p['source_end_byte']].decode('utf8')==p['raw_text'];words.append(p['projected_word'])
    unseen=sorted(set(''.join(words))-set(design['alphabet']));windows.append(dict(window_start=start,word_records=source,unseen_characters=unseen))
    for mode in cfg['mechanisms']:
        book=next(b['symbol_by_action'] for b in design['codebooks'] if b['window_start']==start and b['mechanism']==mode)
        for k in cfg['withheld_K']:
            withheld=design['withholding_order'] if k=='ALL' else design['withholding_order'][:k]
            if not unseen:request,truth=construct_control(words,design['alphabet'],book,mode,withheld)
            for lexicon in cfg['lexica']:
                qid=f'W{start}_{mode}_K{k}_{lexicon}';meta=dict(query_id=qid,window_start=start,mechanism=mode,withheld_K=k,lexicon=lexicon,source_role=cfg['source_role'],oracle_key_anchors=True,oracle_same_work_coverage=lexicon=='FULL_ORACLE')
                if unseen:requests.append(dict(**meta,status='NOT_READY_UNSEEN_LETTER',unseen_characters=unseen));truths.append(dict(query_id=qid,status='NOT_READY_UNSEEN_LETTER',original_words=words));continue
                requests.append(dict(**meta,status='READY',solver_request=request));truths.append(dict(query_id=qid,**truth))
assert len(requests)==cfg['queries']
out=Path('results/E693/v1/INPUT');out.mkdir(parents=True,exist_ok=False);dump(out/'vocabularies.json',dict(DESIGN=design['words'],FULL_ORACLE=full));savegz(out/'requests.jsonl.gz',requests);savegz(out/'truth_only.jsonl.gz',truths);dump(out/'selected_raw_word_windows.json',windows);dump(out/'preparation_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),queries=len(requests),ready=sum(q['status']=='READY' for q in requests),selected_word_rows=len(selected),other_rows_skipped_without_json_parse=skipped,design_frozen_before_selected_values=True,solver_requests_separate_from_truth=True,raw_byte_spans_verified=True,source_already_exposed=True));print(load(out/'preparation_receipt.json'))
