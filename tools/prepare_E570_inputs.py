from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E570_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E570/v1');out.mkdir(parents=True,exist_ok=False);cases=[];mapping=dict(zip('abc',p['unit_inventory']))
for mask in p['masks']:
    words=[[mapping[c] for c in word] for i,word in enumerate(p['plain_word_universe']) if mask>>i&1]
    for ti,raw in enumerate(p['raw_templates']):cases.append(dict(case_id=mask*6+ti,mask=mask,template=ti,plaintext_words=words,observed_occurrences=raw,unit_inventory=p['unit_inventory'],atom_alphabet=p['atom_alphabet'],max_codeword_length=2))
target=out/'matrix_inputs.json';dump(target,cases);freeze=Path('data/metadata/E570_solver_input_freeze.json');assert not freeze.exists();dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_all_case_solving=True,bindings={target.as_posix():sha(target)},cases=1536,no_actual_key_or_source_alignment_in_inputs=True));print(dict(prepared=len(cases)))
