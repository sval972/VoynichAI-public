from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E228/v1');reg=load('data/metadata/E228_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'cases.json').exists();ledger=load('results/E218/v1/audit_only_truth.json');cases=[]
assert len(ledger)==16
for i,z in enumerate(ledger):
    for rate,offset in (('0',0),('0.03',1)):
        unit=z['source_unit']+offset;old=load(f'results/E216/v1/units/{unit:04d}.json');base={r['arm']:r for r in old}
        assert len(base)==4
        for r in old:assert (r['message_id'],r['language'],r['kind'],r['version'],r['rate'])==(z['message_id'],z['language'],z['kind'],'v2',rate)
        cases.append(dict(case_id=f'{i:02d}_{rate}',ledger_index=i,source_unit=unit,message_index=old[0]['message_index'],message_id=z['message_id'],language=z['language'],kind=z['kind'],rate=rate,tokens=old[0]['result']['tokens'],truth=z['literal_truth'],baseline_matching=base['MATCHING_BIGRAM'],baseline_other=base['OTHER_LANGUAGE_BIGRAM'],source_sha256=sha(f'results/E216/v1/units/{unit:04d}.json')))
assert len(cases)==32;dump(O/'cases.json',cases);dump(O/'interface_freeze.json',dict(cases=32,outputs=64,known_key=True,existing_encoder_outputs_unchanged=True,before_new_decode=True,cases_sha256=sha(O/'cases.json')));print(dict(status='prepared',cases=32))
