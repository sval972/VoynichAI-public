from pathlib import Path
import sys,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
cfg=load('data/metadata/E708_preregistration.json');verify_bindings(cfg['bindings']);verify_bindings(load('data/metadata/E708_transfer_code_freeze.json')['bindings']);check_guard('E708_INDEPENDENT_QUALIFICATION_AND_PLACEMENTS');assert load('results/E708/v1/QUALIFICATION/independent_audit.json')['all_complete']
alphabet=load('results/E702/v1/DESIGN/private_codebooks.json')['alphabet'];assert len(alphabet)==36;rng=random.Random(708);books=[]
for i,start in enumerate(cfg['source_starts']):
    opaque=['B'+str(i)+'_U'+str(j).zfill(2) for j in range(36)];rng.shuffle(opaque);order=list(range(4));rng.shuffle(order);books.append(dict(start=start,letter_to_unit=dict(zip(alphabet,opaque,strict=True)),row_order_permutation=order))
out=Path('results/E708/v1/DESIGN');out.mkdir(parents=True,exist_ok=False);dump(out/'frozen_books.json',dict(alphabet=alphabet,books=books,before_selected_source_values=True));print(dict(books=2,alphabet=36,source_values_not_read=True))
