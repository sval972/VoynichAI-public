from pathlib import Path
from itertools import combinations
from fractions import Fraction as F
from math import factorial
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.run_E211_context_graph import serialize
from src.statistics.compiled_length_channel_key import CompiledLengthChannelKey
from src.imaging.ctc_numpy import edit_distance as distance
from tools.E246_supplied_length_key_helpers import possible
O=Path('results/E254/v1');reg=load('data/metadata/E254_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');W={tuple(letters[i] for i in z['term']):F(*z['weight'])/23 for z in export['EN']['3']};requests=load('results/E249/v1/requests.json');truths=load('results/E249/v1/audit_only_truth.json');selections=[]
def metrics(result,tr,ps):
    key=result['key'];texts=[r['selected_plaintext'] for r in result['records']];obs=tr['truth_observed_symbols'];return dict(edit_errors=sum(distance(a,b) for a,b in zip(tr['truth_streams'],texts)),exact_messages=sum(a==b for a,b in zip(tr['truth_streams'],texts)),observed_key_agreement=sum(key[i]==tr['truth_key'][i] for i in obs)/len(obs),possible_key_agreement=sum(key[i]==tr['truth_key'][i] for i in ps)/len(ps))
for index in reg['request_indices']:
    r=requests[index];tr=truths[index];old=load(f'results/E249/v1/searches/{index:02d}.json')['result']['candidate_models']['EN'];key=old['selected_key'];g=CompiledLengthChannelKey(r['book'],{p[0]:v for p,v in W.items() if len(p)==1},{p:v for p,v in W.items() if len(p)==2},F(r['rate']),r['streams'],r['lengths'],{p:v for p,v in W.items() if len(p)==3});ps=possible(g);baseline=g.evaluate(key,cache=False);known=g.evaluate(tr['truth_key'],cache=False);assert serialize(baseline['best_path_product'])==old['selected_score'] and serialize(baseline['records'])==old['selected_records'];dump(O/f'baseline_{index:02d}.json',serialize(baseline));dump(O/f'truekey_{index:02d}.json',serialize(known));base=baseline['best_path_product'];winner=None;block=[]
    for j,(a,b) in enumerate(combinations(range(23),2)):
        k=list(key);k[a],k[b]=k[b],k[a];out=g.evaluate(k,cache=False);row=dict(move_index=j,pair=[a,b],result=serialize(out),metrics=metrics(out,tr,ps));block.append(row)
        if out['best_path_product']>base and(winner is None or out['best_path_product']>F(*winner['result']['best_path_product']) or out['best_path_product']==F(*winner['result']['best_path_product']) and tuple(k)<tuple(winner['result']['key'])):winner=row
        if (j+1)%32==0 or j==252:
            savegz(O/'units'/f'{index:02d}_{j+1-len(block):03d}.jsonl.gz',block);block=[];dump(O/'progress.json',dict(request_index=index,candidates=j+1,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
            if time.perf_counter()-begin>5400:dump(O/'incomplete.json',dict(request_index=index,candidates=j+1,gates_not_scored=True));sys.exit(2)
    chosen=baseline if winner is None else g.evaluate(winner['result']['key'],cache=False);selections.append(dict(request_index=index,chosen_move_index=None if winner is None else winner['move_index'],baseline_metrics=metrics(baseline,tr,ps),chosen_metrics=metrics(chosen,tr,ps),chosen_result=serialize(chosen),possible_basis_symbols=ps))
dump(O/'selections.json',selections);dump(O/'execution.json',dict(evaluations=510,numeric_records=2040,candidates=506,seconds=time.perf_counter()-begin,one_neighborhood_only=True,no_new_starts_or_climb=True));print(dict(status='generated',candidates=506))
