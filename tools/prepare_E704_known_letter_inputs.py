from pathlib import Path
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E704_'+n+'.json')['bindings'])
cfg=load('data/metadata/E704_preregistration.json');wanted={i for start in cfg['window_starts'] for i in range(start,start+240)};selected={};skipped=0
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for i,line in enumerate(f):
        if i in wanted:r=json.loads(line);assert r['accepted_sequence_index']==i;selected[i]=r
        else:skipped+=1
        if i==max(wanted):break
assert set(selected)==wanted;alphabet=load('results/E700/v1/MODELS/design.json')['alphabet'];raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();requests=[];truths=[]
for start in cfg['window_starts']:
    wid=f'W{start}';records=[selected[i] for i in range(start,start+240)];words=[];cuts=[];n=0
    for r in records:
        p=r['projection'];assert p['raw_text']==p['projected_word']==raw[p['source_start_byte']:p['source_end_byte']].decode('utf8');words.append(p['projected_word']);n+=len(words[-1]);cuts.append(n)
    text=''.join(words);unseen=sorted(set(text)-set(alphabet));requests.append(dict(window_id=wid,status='NOT_READY_UNSEEN_LETTER' if unseen else 'READY',oracle_letterstream=text,reference_cuts_hidden=True));truths.append(dict(window_id=wid,source_records=records,original_words=words,reference_cuts=cuts,unseen_characters=unseen))
out=Path('results/E704/v1/INPUT');out.mkdir(parents=True,exist_ok=False);savegz(out/'letterstream_requests.jsonl.gz',requests);savegz(out/'reference_cuts_only.jsonl.gz',truths);dump(out/'preparation_receipt.json',dict(windows=len(requests),selected_word_rows=len(selected),other_rows_skipped_unparsed=skipped,oracle_letters_supplied=True,reference_labels_separate=True,baseline_period_frozen_before_new_values=True));print([dict(window=q['window_id'],status=q['status'],letters=len(q['oracle_letterstream'])) for q in requests])
