from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E226_unknown_language_helpers import validate_request
O=Path('results/E226/v1');reg=load('data/metadata/E226_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'requests.json').exists();source=load('results/E223/v1/requests.json');truth=load('results/E223/v1/audit_only_truth.json');oldstarts=load('results/E223/v1/initial_keys.json');requests=[];ledger=[];common={}
for i,(r,tr) in enumerate(zip(source,truth)):
    assert r['request_id']==tr['request_id']
    if len(r['streams'])!=4:continue
    request=dict(request_id=r['request_id'],streams=r['streams']);validate_request(request);requests.append(request)
    common[r['request_id']]=oldstarts[r['request_id']][1:];assert len(common[r['request_id']])==3
    ledger.append(dict(source_request_index=i,truth=tr,role='AUDIT_ONLY_NOT_SOLVER_INPUT'))
requests.sort(key=lambda r:r['request_id']);byid={z['truth']['request_id']:z for z in ledger};ledger=[byid[r['request_id']] for r in requests];assert len(requests)==16
dump(O/'requests.json',requests);dump(O/'common_random_starts.json',common);dump(O/'audit_only_truth.json',ledger)
dump(O/'interface_freeze.json',dict(request_sha256=sha(O/'requests.json'),common_random_sha256=sha(O/'common_random_starts.json'),audit_truth_sha256=sha(O/'audit_only_truth.json'),requests=16,restarts=128,before_search=True,true_language_and_frequency_start_excluded_from_solver=True,opaque_ID_order_not_source_blocks=True,known_family_components_and_alphabet=True,prior_exposed_FIT=True));print(dict(status='prepared',requests=16))
