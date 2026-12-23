from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E240/v1');reg=load('data/metadata/E240_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'cases.json').exists();requests=load('results/E233/v1/requests.json');cases=[]
for index,model in ((0,'LA'),(2,'EN')):
    request=requests[index];old=load(f'results/E233/v1/searches/{index:02d}.json')['result']['candidate_models'][model]
    assert request['rate']=='0.03';cases.append(dict(request_index=index,model=model,initial_key=old['selected_key'],baseline_score=old['selected_score'],**request))
dump(O/'cases.json',cases);print(dict(prepared=2))
