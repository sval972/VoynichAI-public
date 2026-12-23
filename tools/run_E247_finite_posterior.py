from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.run_E211_context_graph import serialize
from src.statistics.finite_cipher_posterior import models,latent,observations,posterior,MODEL_NAMES
O=Path('results/E247/v1');reg=load('data/metadata/E247_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();(O/'latent').mkdir();begin=time.perf_counter();index=rows=paths=0;norm=[]
for L in range(1,5):
    for rate in ('0','0.03','1'):
        distributions={m:[latent(model,L,k,F(rate)) for k in ((0,1),(1,0))] for m,model in models().items()};joint=[]
        for m in MODEL_NAMES:
            for ki,d in enumerate(distributions[m]):
                mass=sum((v[0] for row in d.values() for v in row.values()),F(0));count=sum(v[3] for row in d.values() for v in row.values());paths+=count;norm.append(dict(case_index=index,model=m,key_index=ki,total_mass=serialize(mass),positive_hidden_paths=count,observations=len(d)));joint.append(dict(model=m,key_index=ki,observations=[dict(tokens=list(obs),plaintext_rows=serialize(values)) for obs,values in sorted(d.items())]))
        savegz(O/'latent'/f'{index:02d}.jsonl.gz',joint);chunk=[];case_rows=0
        for j,obs in enumerate(observations(L)):
            r=posterior(distributions,obs,L);r.update(case_index=index,length=L,rate=rate,row_index=j);chunk.append(serialize(r));case_rows+=1;rows+=1
            if len(chunk)==1000:savegz(O/'units'/f'{index:02d}_{j+1-len(chunk):05d}.jsonl.gz',chunk);chunk=[]
        if chunk:savegz(O/'units'/f'{index:02d}_{case_rows-len(chunk):05d}.jsonl.gz',chunk)
        dump(O/'progress.json',dict(cases=index+1,posterior_rows=rows,positive_hidden_paths=paths,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True);index+=1
        if time.perf_counter()-begin>600:dump(O/'incomplete.json',dict(cases=index,rows=rows,gates_not_scored=True));sys.exit(2)
assert rows==139800 and index==12;dump(O/'normalization.json',norm);dump(O/'execution.json',dict(cases=12,family_key_generations=72,posterior_rows=rows,positive_hidden_paths=paths,seconds=time.perf_counter()-begin,no_source_or_native=True));print(load(O/'execution.json'))
