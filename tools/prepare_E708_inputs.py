from pathlib import Path
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','transfer_code_freeze','transfer_books_freeze']:verify_bindings(load('data/metadata/E708_'+n+'.json')['bindings'])
cfg=load('data/metadata/E708_preregistration.json');design=load('results/E708/v1/DESIGN/frozen_books.json');alphabet=design['alphabet'];shift=dict(zip(alphabet,alphabet[1:]+alphabet[:1],strict=True));wanted={i for start in cfg['source_starts'] for i in range(start,start+124)};selected={}
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for i,line in enumerate(f):
        if i in wanted:r=json.loads(line);assert r['accepted_sequence_index']==i;selected[i]=r
        if i==max(wanted):break
assert set(selected)==wanted;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();requests=[];truths=[]
for book in design['books']:
    start=book['start'];source=[selected[i] for i in range(start,start+124)];words=[]
    for r in source:
        p=r['projection'];assert p['raw_text']==p['projected_word']==raw[p['source_start_byte']:p['source_end_byte']].decode('utf8');words.append(p['projected_word'])
    picks=[];seen=set()
    for offset,word in enumerate(words[:100]):
        if len(word)>=4 and word not in seen:picks.append(offset);seen.add(word)
        if len(picks)==4:break
    unseen=sorted(set(''.join(words))-set(alphabet));ready=len(picks)==4 and not unseen
    labels=[words[i] for i in picks];literal=book['letter_to_unit'];order=book['row_order_permutation'];probe=''.join(words[100:124])
    rows=[dict(id='R'+str(j),units=[literal[c] for c in labels[i]]) for j,i in enumerate(order)] if ready else []
    truth=dict(group_start=start,source_records=source,selected_offsets=picks,selected_words=labels,probe_words=words[100:124],probe_text=probe,ready=ready,unseen_characters=unseen);truths.append(truth)
    for K in cfg['K']:
        for association in cfg['associations']:
            for arm in cfg['identity_arms']:
                qid='S'+str(start)+'_K'+str(K)+'_'+association+'_'+arm;meta=dict(query_id=qid,group_start=start,K=K,association=association,identity_arm=arm)
                if not ready:requests.append(dict(**meta,status='NOT_READY_INVENTORY_OR_WORDS'));continue
                clues=[dict(id='C'+str(i),forms=[labels[i] if arm=='TRUE_WORDS' else ''.join(shift[c] for c in labels[i])],allowed_placements=[dict(row_id='R'+str(order.index(i)),start=0)] if association=='ORACLE_ROW_START' else None) for i in range(K)]
                requests.append(dict(**meta,status='READY',request=dict(alphabet=alphabet,rows=rows,clues=clues,distinct_rows=False),probe_units=[literal[c] for c in probe],observed_scope=sorted({u for row in rows for u in row['units']}|{literal[c] for c in probe})))
assert len(requests)==24;out=Path('results/E708/v1/INPUT');out.mkdir(parents=True,exist_ok=False);savegz(out/'requests.jsonl.gz',requests);savegz(out/'truth_only.jsonl.gz',truths);dump(out/'receipt.json',dict(groups=2,queries=24,source_word_records=248,selected_caption_words=sum(len(t['selected_words']) for t in truths),probe_word_occurrences=48,ready_groups=sum(t['ready'] for t in truths),codebooks_frozen_before_selected_values=True,word_boundaries_oracle=True,entire_source_development=True));print(dict(queries=24,ready_groups=sum(t['ready'] for t in truths),selected_words=sum(len(t['selected_words']) for t in truths)))
