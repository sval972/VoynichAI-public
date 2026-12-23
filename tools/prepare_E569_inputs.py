from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E569_constructed_cases import cases,PRESENTATIONS
p=load('data/metadata/E569_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E569/v1');out.mkdir(parents=True,exist_ok=False);(out/'solver_inputs').mkdir();(out/'generator_truth').mkdir();paths=[];catalog=[]
for case in cases():
    raw=[''.join(case['codewords'][c] for c in word) for word in case['plain_words']]
    for presentation,ids in PRESENTATIONS:
        name=case['identity']+'_'+presentation;mapping=dict(zip('abc',ids));queries=[[mapping[c] for c in word] for word in case['plain_words']];inp=dict(identity=name,plain_queries=queries,observed_raw_wordtypes=sorted(set(raw)),closed_plain_wordtypes=True,max_expansion=2,no_actual_key_or_aligned_source_in_solver=True,source_order_frequency_and_occurrence_allocation_not_supplied=True);truth=dict(identity=name,case=case['identity'],plain_words=case['plain_words'],raw_occurrences=raw,unit_ids=mapping,actual_key=sorted([[mapping[c],value] for c,value in case['codewords'].items()]),actual_codebook=case['codewords'],audit_only_not_passed_to_solver=True);a=out/'solver_inputs'/(name+'.json');b=out/'generator_truth'/(name+'.json');dump(a,inp);dump(b,truth);paths.extend([a.as_posix(),b.as_posix()]);catalog.append(dict(identity=name,solver_input=a.as_posix(),generator_truth=b.as_posix()))
dump(out/'input_catalog.json',catalog);paths.append((out/'input_catalog.json').as_posix());target=Path('data/metadata/E569_solver_input_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_all_inverse_solving=True,bindings={s:sha(s) for s in paths},constructed_controls=3,presentations=2,source_free_and_not_blind=True));print(dict(frozen_solver_inputs=len(catalog)))
