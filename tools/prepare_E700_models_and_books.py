from pathlib import Path
from collections import Counter
import sys,gzip,json,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.exact_char_prior import fit_prior
for n in ['preregistration','oracle_code_freeze','oracle_output_freeze','transfer_code_freeze','neighbor_freeze']:verify_bindings(load('data/metadata/E700_'+n+'.json')['bindings'])
cfg=load('data/metadata/E700_preregistration.json');words=[]
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for i,line in enumerate(f):
        r=json.loads(line);p=r['projection'];assert r['accepted_sequence_index']==i and p['status']=='ACCEPTED' and p['raw_text']==p['projected_word'];words.append(p['projected_word'])
        if i==19999:break
assert len(words)==20000;alphabet=load('results/E695/v1/MODELS/design.json')['alphabet'];assert sorted(set(''.join(words)))==alphabet;strings=[' '.join(words[i:i+24]) for i in range(0,20000,24)];models=dict(BASE_CONTINUOUS_M2=load('results/E695/v1/MODELS/frozen_models.json')['M2'],WORD_SPACE_M2=fit_prior(strings,2,alphabet+[' ']));rng=random.Random(700);books=[]
for wi,start in enumerate(cfg['window_starts']):
    actions=['LIT:'+c for c in alphabet]+['NULL','COPY'];labels=[f'W{wi}_S{i:02d}' for i in range(len(actions))];rng.shuffle(labels);books.append(dict(window_start=start,symbol_by_action=dict(zip(actions,labels,strict=True))))
out=Path('results/E700/v1/MODELS');out.mkdir(parents=True,exist_ok=False);dump(out/'frozen_models.json',models);dump(out/'word_space_training_strings.json',strings);dump(out/'design.json',dict(alphabet=alphabet,training_words=20000,training_strings=len(strings),base_training_characters=87574,space_model_training_characters=sum(map(len,strings)),inserted_training_spaces=sum(s.count(' ') for s in strings),letter_counts=dict(sorted(Counter(''.join(words)).items())),encoder_seed=700,codebooks=books,before_new_selected_source_values=True));print(dict(training_strings=len(strings),SPACE_training_characters=sum(map(len,strings)),spaces=sum(s.count(' ') for s in strings),model_contexts=len(models['WORD_SPACE_M2']['context_counts'])))
