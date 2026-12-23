from pathlib import Path
from collections import Counter
import sys,gzip,json,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.exact_char_prior import fit_prior
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze']:verify_bindings(load('data/metadata/E695_'+n+'.json')['bindings'])
cfg=load('data/metadata/E695_preregistration.json');words=[]
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for i,line in enumerate(f):
        r=json.loads(line);assert r['accepted_sequence_index']==i;p=r['projection'];assert p['status']=='ACCEPTED' and p['raw_text']==p['projected_word'];words.append(p['projected_word'])
        if i==19999:break
assert len(words)==20000;strings=[''.join(words[i:i+24]) for i in range(0,len(words),24)];freq=Counter(''.join(words));alphabet=sorted(freq);ranked=sorted(freq,key=lambda c:(-freq[c],c));models={name:fit_prior(strings,order,alphabet) for name,order in [('U0',0),('M2',2)]};rng=random.Random(695);books=[]
for wi,start in enumerate(cfg['window_starts']):
    tokens=['LIT:'+c for c in alphabet]+['NULL','COPY'];labels=[f'W{wi}_U{i:02d}' for i in range(len(tokens))];rng.shuffle(labels);books.append(dict(window_start=start,symbol_by_action=dict(zip(tokens,labels,strict=True))))
out=Path('results/E695/v1/MODELS');out.mkdir(parents=True,exist_ok=False);dump(out/'training_strings.json',strings);dump(out/'frozen_models.json',models);dump(out/'design.json',dict(training_words=20000,training_block_words=24,training_strings=len(strings),training_characters=sum(map(len,strings)),alphabet=alphabet,letter_counts=dict(sorted(freq.items())),withholding_order=ranked,seed=695,codebooks=books,later_window_values_parsed=False));print(dict(training_words=20000,training_strings=len(strings),training_characters=sum(map(len,strings)),alphabet=len(alphabet),M2_contexts=len(models['M2']['context_counts'])))
