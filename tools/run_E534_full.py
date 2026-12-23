from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.segmented_lexical_adapter import decode_key,encoder_consistency
p=load('data/metadata/E534_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E534_solver_input_binding_v1.json')['bindings']);o=Path('results/E534/v1');assert not (o/'full_inference_summary.json').exists();start=time.monotonic();summaries=[];inp=load('results/E498/v1/case_0.json')['input'];truth=inp['actual_observed_key'];counter=load('results/E500/v1/admissible_countermodels.json')[0]['full_key']
for identity in ['CANONICAL','HASH_00','HASH_01','HASH_02']:
 assert time.monotonic()-start<p['phase_seconds'];then=time.monotonic();status=None
 try:
  q=subprocess.run([sys.executable,'-X','utf8','tools/solve_E534_worker.py',identity],capture_output=True,timeout=p['child_seconds']);(o/f'{identity}_worker.stdout').write_bytes(q.stdout);(o/f'{identity}_worker.stderr').write_bytes(q.stderr)
  if q.returncode!=0:status='REFUSED_WORKER_ERROR'
 except subprocess.TimeoutExpired as e:
  (o/f'{identity}_worker.stdout').write_bytes(e.stdout or b'');(o/f'{identity}_worker.stderr').write_bytes(e.stderr or b'');status='TIME_CENSORED_NO_RESULT'
 if status:
  row=dict(presentation=identity,status=status,seconds=time.monotonic()-then,not_zero_or_unique=True);summaries.append(row);dump(o/f'{identity}_evaluated_result.json',row);continue
 raw=load(o/f'{identity}_raw_solver_result.json');r=raw['result'];a=load(o/f'{identity}_adapter_bridge.json');keys=[decode_key(a,k) for k in r['partial_keys']];normalized=sorted(keys);actual_present=truth in keys;counter_present=counter in keys
 for key in keys:assert all(c['consistent'] for c in encoder_consistency(inp['encoded'],key,'BASE_MARK')) and all(''.join(dict(key)[u] for u in word) in inp['vocabulary'] for word in inp['encoded'])
 if r['status']=='COMPLETE':assert actual_present and counter_present and len(keys)>=2
 readings=[[''.join(dict(key)[u] for u in word) for word in inp['encoded']] for key in keys];ledger=[]
 for wi,actual in enumerate(inp['actual_plaintext']):
  options=sorted({row[wi] for row in readings});same=len(options)==1;ledger.append(dict(word_index=wi,readings=options,unanimous=same,unanimous_reading_correct=(options[0]==actual) if same else None,agreement_scope='COMPLETE_MODEL_SET' if r['status']=='COMPLETE' else 'PARTIAL_RETURNED_LIST_NO_TRUST'))
 dump(o/f'{identity}_decoded_raw_unit_keys.json',normalized);dump(o/f'{identity}_word_reading_ledger.json',ledger);row=dict(presentation=identity,status=r['status'],solutions=len(keys),nodes=r['nodes'],seconds=raw['seconds'],actual_key_present=actual_present,known_countermodel_present=counter_present,distinct_reading_vectors=len({tuple(row) for row in readings}),unanimous_positions=sum(r['unanimous'] for r in ledger),wrong_unanimous_positions=sum(r['unanimous_reading_correct'] is False for r in ledger),varying_positions=sum(len(r['readings'])>1 for r in ledger),not_key_or_language_selection=True);summaries.append(row);dump(o/f'{identity}_evaluated_result.json',row);dump(o/'full_progress.json',dict(completed=len(summaries),seconds=time.monotonic()-start));print(row,flush=True)
complete=[r for r in summaries if r['status']=='COMPLETE'];sets=[load(o/f"{r['presentation']}_decoded_raw_unit_keys.json") for r in complete];same=all(s==sets[0] for s in sets) if sets else None;assert same is not False;dump(o/'full_inference_summary.json',dict(status='pass_execution_with_censoring_preserved',presentations=summaries,complete_presentations=len(complete),complete_key_sets_equal=same,source_unitizer_supplied_not_inferred=True,not_native_or_fresh_validation=True,seconds=time.monotonic()-start))
