from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.E242_supplied_length_helpers import graphs,strata,gates
from tools.E212_context_helpers_v2 import exact_distance
O=Path('results/E242/v1');reg=load('data/metadata/E242_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();G=graphs();rows=[];begin=time.perf_counter()
for case in load('results/E228/v1/cases.json'):
    assert len(case['truth'])==120;old={r['arm']:r for r in load(f"results/E235/v1/units/{case['ledger_index']:02d}_{case['rate']}.json")};local=[]
    for arm,model in (('MATCHING_TRIGRAM',case['language']),('OTHER_LANGUAGE_TRIGRAM','EN' if case['language']=='LA' else 'LA')):
        for normalized in (True,False):
            g=G[model,case['rate'],normalized];r=g.parse_length(case['tokens'],120);e,n=g.edges(case['tokens']);T=g.stream_mass(e,n,case['truth']);pred=r['selected_plaintext'];S=r['selected_stream_weight'];z={k:case[k] for k in ('case_id','ledger_index','language','kind','rate','message_id')};z.update(arm=arm,candidate_model=model,normalized=normalized,result=serialize(r),known_truth_weight=serialize(T),known_truth_retained=T>0,supplied_length=120,decoded_length=len(pred or ''),edit_errors=exact_distance(case['truth'],pred or ''),exact=pred==case['truth'],old_edit_errors=old[arm]['edit_errors'],old_exact=old[arm]['exact'],old_selected_plaintext=old[arm]['result']['selected_plaintext'],truth_vs_selected='truth_above' if T>S else 'selected_above' if S>T else 'tie');rows.append(z);local.append(z)
    dump(O/'units'/f"{case['ledger_index']:02d}_{case['rate']}.json",local);dump(O/'progress.json',dict(cases=len(rows)//4,outputs=len(rows),seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(outputs=len(rows),gates_not_scored=True));sys.exit(2)
ss=strata(rows);gg=gates(rows,ss);dump(O/'strata.json',ss);dump(O/'summary.json',dict(gates=gg,supplied_length_recovery_gate=all(gg.values()),outputs=128,source_messages=16,known_key=True,supplied_true_length=120,not_language_discrimination_gate=True,same_E228_encodings=True,no_native_or_language_identity_claim=True,seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
