from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz
from tools.run_E211_context_graph import serialize
from tools.E216_channel_helpers import *
O=Path('results/E216/v1');reg=load('data/metadata/E216_preregistration.json')
for p,h in {**reg['code'],**reg['inputs']}.items():assert sha(p)==h
assert sha(reg['protocol'])==reg['sha256'] and not (O/'units').exists()
models=cache();messages=readgz('results/E212/v2/messages.jsonl.gz');(O/'units').mkdir();out=[];start=time.perf_counter()
for file in sorted(Path('results/E212/v2/units').glob('*.json')):
 local=[]
 for old in load(file):
  graph=models[old['version'],old['language'],old['arm'],old['rate']];tokens=old['result']['tokens'];r=graph.parse(tokens);edges,n=graph.edges(tokens);msg=messages[old['message_index']];known=graph.stream_mass(edges,n,msg['truth']);pred=r['selected_plaintext'];plain=pred if pred is not None else ''
  cert=classify(r['total_weight'],known,r['selected_stream_weight'],r['best_path_weight'],pred==msg['truth']) if known>0 and r['paths'] else dict(category='truth_missing',truth_unique_mass_maximizer_certified=False)
  z={x:old[x] for x in ('unit','message_index','message_id','language','group','kind','version','rate','arm')};z.update(result=serialize(r),known_truth_weight=serialize(known),known_truth_conditional_mass=serialize(known/r['total_weight']) if r['paths'] else None,target_length=120,decoded_length=len(plain),edit_errors=exact_distance(msg['truth'],plain),exact=pred==msg['truth'],unknown=pred is None,known_truth_retained=known>0,old_edit_errors=old['edit_errors'],mass_certificate=cert);local.append(z);out.append(z)
 dump(O/'units'/file.name,local)
 if (old['unit']+1)%8==0:dump(O/'progress.json',dict(units=old['unit']+1,outputs=len(out),seconds=time.perf_counter()-start));print(load(O/'progress.json'),flush=True)
 if time.perf_counter()-start>3600:dump(O/'incomplete.json',dict(stage='source_decode',outputs=len(out),gates_not_scored=True));sys.exit(2)
assert len(out)==1504;stats=strata(out);assert len(stats)==64;gg=gates(out,stats);dump(O/'strata.json',stats);dump(O/'summary.json',dict(gates=gg,joint_recovery_gate=all(gg.values()),messages=94,units=376,outputs=1504,strata=64,exact_messages=sum(z['exact'] for z in out),known_key_supplied=True,adaptive_previously_exposed_FIT=True,no_encoder_or_source_role_change=True,not_full_original_encoder_likelihood_or_native_translation=True,seconds=time.perf_counter()-start));print(load(O/'summary.json'),flush=True)