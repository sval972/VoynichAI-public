from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
import sys,json,gzip,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','exact_count_adapter_binding','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze']:verify_bindings(load('data/metadata/E693_'+n+'.json')['bindings'])
cfg=load('data/metadata/E693_preregistration.json');counts=Counter();letters=Counter();last=-1
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for ordinal,line in enumerate(f):
        row=json.loads(line);assert row['accepted_sequence_index']==ordinal;projection=row['projection'];assert projection['status']=='ACCEPTED' and projection['raw_text']==projection['projected_word'];word=projection['projected_word'];counts[word]+=1;letters.update(word);last=ordinal
        if ordinal==19999:break
assert last==19999
alphabet=sorted(letters);ranked=sorted(letters,key=lambda c:(-letters[c],c));rng=random.Random(cfg['seed']);books=[]
for wi,start in enumerate(cfg['window_starts']):
    for mi,mode in enumerate(cfg['mechanisms']):
        tokens=['LIT:'+c for c in alphabet]+['NULL','COPY'];labels=[f'W{wi}M{mi}_U{i:02d}' for i in range(len(tokens))];rng.shuffle(labels);books.append(dict(window_start=start,mechanism=mode,symbol_by_action=dict(zip(tokens,labels,strict=True))))
out=Path('results/E693/v1/DESIGN');out.mkdir(parents=True,exist_ok=False);dump(out/'design.json',dict(utc=datetime.now(timezone.utc).isoformat(),source_word_indices=[0,20000],word_occurrences=20000,word_counts=dict(sorted(counts.items())),words=sorted(counts),letter_counts=dict(sorted(letters.items())),alphabet=alphabet,withholding_order=ranked,codebooks=books,seed=cfg['seed'],later_window_values_parsed=False,whole_work_already_exposed_development=True));print(dict(design_types=len(counts),alphabet=len(alphabet),codebooks=len(books),later_values_parsed=False))
