from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.layered_codebook_readability import diagnose,fresh_singleton_extension
p=load('data/metadata/E597_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E597_input_freeze.json')['bindings']);check_guard('E597_READABILITY_INPUT_PREPARATION');out=Path('results/E597/v1');(out/'decisions').mkdir(exist_ok=False);started=time.monotonic();paths=[];counts={}
for case in load(out/'cases.json'):
    if time.monotonic()-started>=p['max_seconds']:break
    formal=dict(case['formal_partial_key']);rendered=dict(case['rendered_partial_key']);f=diagnose(formal,p['remainder_states']);r=diagnose(rendered,p['remainder_states']);extension=fresh_singleton_extension(formal,case['unit_inventory'],case['original_alphabet']);record=dict(case_id=case['case_id'],kind=case['kind'],model_id=case['model_id'],formal=f,rendered=r,formal_full_extension=extension,no_global_family_exclusion_or_translation=True);path=out/'decisions'/f'case_{case["case_id"]:03d}.json';dump(path,record);paths.append(path.as_posix())
    for layer,d in [('formal',f),('rendered',r)]:counts.setdefault(case['kind']+'|'+layer,collections.Counter())[str(d['uniquely_decodable'])]+=1
    dump(out/'progress.json',dict(processed=len(paths),registered=262,seconds=time.monotonic()-started));print(dict(case=case['case_id'],formal=f['uniquely_decodable'],rendered=r['uniquely_decodable'],extension=extension['status']),flush=True)
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==262 else 'TIME_CENSORED',processed=len(paths),registered=262,decision_paths=paths,by_kind_and_layer={k:dict(v) for k,v in counts.items()},seconds=time.monotonic()-started,no_entire_key_family_or_language_exclusion=True))
