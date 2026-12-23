from pathlib import Path
from fractions import Fraction as F
import sys,json,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.E237_iid_emission_helpers import models,queries,graph
from src.statistics.iid_code_emissions import derive_emissions
O=Path('results/E237/v1');reg=load('data/metadata/E237_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'grid').exists();(O/'grid').mkdir();begin=time.perf_counter();records=0
for mi,m in enumerate(models()):
    rr=[]
    for rate in (F(0),F(3,100),F(1)):
        for enabled in (False,True):
            for emission in (False,True):
                g=graph(m,rate,enabled,emission)
                for qi,tokens in enumerate(queries()):
                    r=g.parse(tokens);rr.append(dict(model_index=mi,query_index=qi,rate=serialize(rate),component_enabled=enabled,emission_enabled=emission,result=serialize(r),reachable_states=g.last_reachability['reachable_states']));records+=1
    dump(O/'grid'/f'{mi:02d}.json',rr);dump(O/'progress.json',dict(models=mi+1,graph_records=records,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>600:dump(O/'incomplete.json',dict(records=records,gates_not_scored=True));sys.exit(2)
assert records==23256
long=[]
for mi,m in enumerate(models()):
    for n in (100,500):long.append(dict(model_index=mi,length=n,result=serialize(graph(m,F(3,100),True,True).parse(['x'*n]))))
dump(O/'long.json',long)
u=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf-8').splitlines()];b=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf-8').splitlines()]
counts={'alpha':28,'beta1':14,'beta2':11,'beta3':11,'gamma1':7,'gamma2':7};book,emissions,acceptance=derive_emissions(u,b,counts)
dump(O/'source_book.json',book);dump(O/'source_emissions.json',[dict(ciphertext=g,plaintext=p,weight=serialize(v)) for (g,p),v in sorted(emissions.items())]);dump(O/'source_acceptance.json',[dict(plaintext=p,weight=serialize(v)) for p,v in sorted(acceptance.items())])
lowest=min(acceptance.values());tail=(1-lowest)**10000;bound=tail<=F(1,2)**1000
dump(O/'source_summary.json',dict(alphabet=23,component_rows=552,bigram_rows=529,emission_entries=len(emissions),min_acceptance=serialize(lowest),max_acceptance=serialize(max(acceptance.values())),IID_worst_fuse_unsafe_le_two_power_minus1000=bound,tail_numerator_bits=tail.numerator.bit_length(),tail_denominator_bits=tail.denominator.bit_length(),not_finite_deck_likelihood=True))
dump(O/'execution.json',dict(graph_records=records,long_records=12,seconds=time.perf_counter()-begin,no_source_plaintext_or_E233_outcome_access=True));print(load(O/'execution.json'))
