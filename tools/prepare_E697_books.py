from pathlib import Path
import sys,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E697_'+n+'.json')['bindings'])
cfg=load('data/metadata/E697_preregistration.json');alphabet=load('results/E695/v1/MODELS/design.json')['alphabet'];rng=random.Random(cfg['encoder_seed']);books=[]
for wi,start in enumerate(cfg['window_starts']):
    actions=['LIT:'+c for c in alphabet]+['NULL','COPY'];labels=[f'W{wi}_C{i:02d}' for i in range(len(actions))];rng.shuffle(labels);books.append(dict(window_start=start,symbol_by_action=dict(zip(actions,labels,strict=True))))
out=Path('results/E697/v1/DESIGN');out.mkdir(parents=True,exist_ok=False);dump(out/'private_codebooks.json',dict(alphabet=alphabet,encoder_seed=cfg['encoder_seed'],codebooks=books,before_selected_source_values=True));print(dict(books=len(books),alphabet=len(alphabet),new_selected_source_values_read=False))
