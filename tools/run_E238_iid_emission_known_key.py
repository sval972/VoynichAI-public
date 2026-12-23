from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.E238_iid_emission_known_key_helpers import graphs,groups,gates
from tools.E212_context_helpers_v2 import exact_distance
O=Path('results/E238/v1');reg=load('data/metadata/E238_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();begin=time.perf_counter();G=graphs();rows=[]
for case in load('results/E228/v1/cases.json'):
    old={r['arm']:r for r in load(f"results/E235/v1/units/{case['ledger_index']:02d}_{case['rate']}.json")};local=[]
    for arm,model in (('MATCHING_TRIGRAM',case['language']),('OTHER_LANGUAGE_TRIGRAM','EN' if case['language']=='LA' else 'LA')):
        for flag in (False,True):
            g=G[model,case['rate'],flag];r=g.parse(case['tokens']);e,n=g.edges(case['tokens']);T=g.stream_mass(e,n,case['truth']);pred=r['selected_plaintext'];S=r['selected_stream_weight']
            if not flag:
                a=serialize(r);b=dict(old[arm]['result']);a.pop('score_scope');b.pop('score_scope');assert a==b
            z={k:case[k] for k in ('case_id','ledger_index','language','kind','rate','message_id')};z.update(arm=arm,candidate_model=model,emission_enabled=flag,result=serialize(r),known_truth_weight=serialize(T),known_truth_retained=T>0,target_length=120,decoded_length=len(pred or ''),edit_errors=exact_distance(case['truth'],pred or ''),exact=pred==case['truth'],old_edit_errors=old[arm]['edit_errors'],old_exact=old[arm]['exact'],old_selected_plaintext=old[arm]['result']['selected_plaintext'],truth_vs_selected='truth_above' if T>S else 'selected_above' if S>T else 'tie');rows.append(z);local.append(z)
    dump(O/'units'/f"{case['ledger_index']:02d}_{case['rate']}.json",local);dump(O/'progress.json',dict(cases=len(rows)//4,outputs=len(rows),seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>600:dump(O/'incomplete.json',dict(outputs=len(rows),gates_not_scored=True));sys.exit(2)
ss=groups(rows);gg=gates(rows,ss);dump(O/'strata.json',ss);dump(O/'summary.json',dict(gates=gg,joint_emission_recovery_gate=all(gg.values()),outputs=128,source_messages=16,emission_enabled_outputs=64,known_key=True,IID_not_original_finite_deck=True,no_language_identity_or_native_claim=True,seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
