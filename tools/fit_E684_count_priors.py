from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from src.statistics.exact_char_prior import fit_prior,ExactCharPrior
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','training_code_freeze','training_input_freeze']:verify_bindings(load('data/metadata/E684_'+n+'.json')['bindings'])
cfg=load('data/metadata/E684_preregistration.json');rows=read('results/E684/v1/TRAIN_INPUT/selected_training_rows.jsonl.gz');assert rows and all(1<=r['page_id']<=73 for r in rows);strings=[r['projected_training_text'] for r in rows];extra=load('results/E684/v1/TRAIN_INPUT/source_supplied_alphabet.json');models={}
for spec in cfg['models']:
    models[spec['model_id']]=fit_prior(strings,spec['order'],extra);ExactCharPrior(models[spec['model_id']])
out=Path('results/E684/v1/MODELS');out.mkdir(exist_ok=False);dump(out/'frozen_count_models.json',models);dump(out/'summary.json',dict(all_complete=True,training_rows=len(rows),training_characters=sum(map(len,strings)),models={name:dict(order=m['order'],alphabet_size=len(m['alphabet']),observed_contexts=len(m['context_counts']),training_lines=m['training_lines'],training_characters=m['training_characters']) for name,m in models.items()},pseudocount=[1,10],no_probe_text_or_hyperparameter_choice=True));print(load(out/'summary.json'))
