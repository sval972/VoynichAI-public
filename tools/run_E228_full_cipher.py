from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.E228_full_cipher_helpers import models,stats,gates
from tools.E212_context_helpers_v2 import exact_distance
from src.statistics.stream_mass_certificates import classify
O=Path('results/E228/v1');reg=load('data/metadata/E228_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();graphs=models();begin=time.perf_counter();rows=[]
for case in load(O/'cases.json'):
    local=[]
    for arm,model,baseline in (('MATCHING_TRIGRAM',case['language'],case['baseline_matching']),('OTHER_LANGUAGE_TRIGRAM','EN' if case['language']=='LA' else 'LA',case['baseline_other'])):
        graph=graphs[model,case['rate']];r=graph.parse(case['tokens']);e,n=graph.edges(case['tokens']);T=graph.stream_mass(e,n,case['truth']);pred=r['selected_plaintext'];text=pred or ''
        cert=classify(r['total_weight'],T,r['selected_stream_weight'],r['best_path_weight'],pred==case['truth']) if T and r['paths'] else dict(category='truth_missing',truth_unique_mass_maximizer_certified=False)
        z={k:case[k] for k in ('case_id','ledger_index','source_unit','message_index','message_id','language','kind','rate')}
        z.update(arm=arm,candidate_model=model,result=serialize(r),known_truth_weight=serialize(T),known_truth_conditional_mass=serialize(T/r['total_weight']) if r['paths'] else None,target_length=120,decoded_length=len(text),edit_errors=exact_distance(case['truth'],text),exact=pred==case['truth'],known_truth_retained=T>0,mass_certificate=cert,old_bigram_edit_errors=baseline['edit_errors'],old_bigram_exact=baseline['exact'])
        local.append(z);rows.append(z)
    dump(O/'units'/f"{case['ledger_index']:02d}_{case['rate']}.json",local)
    dump(O/'progress.json',dict(completed_cases=len(rows)//2,outputs=len(rows),seconds=time.perf_counter()-begin,exact_factor_cache_entries=sum(len(g._exact_factor_cache) for g in graphs.values())));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>3600:dump(O/'incomplete.json',dict(outputs=len(rows),gates_not_scored=True));sys.exit(2)
assert len(rows)==64;s=stats(rows);gg=gates(rows,s);dump(O/'strata.json',s);dump(O/'summary.json',dict(gates=gg,joint_full_cipher_gate=all(gg.values()),messages=16,cases=32,outputs=64,strata=16,known_key=True,ambiguous_components_retained=True,same_E216_encodings=True,adaptive_prior_exposed_FIT=True,no_native_or_translation_claim=True,seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
