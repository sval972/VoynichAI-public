from pathlib import Path
from itertools import permutations
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_table_propagation import solve
p=load('data/metadata/E537_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E537/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
test=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_table_propagation'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(test.stderr,encoding='utf8');assert test.returncode==0 and 'Ran 14 tests' in test.stderr
toy=[]
for case in load('results/E535/v1/complete_finite_cases.json'):
    q,d=case['queries'],case['dictionary'];r=solve(q,d);u=sorted(set(''.join(q)));v=sorted(set(''.join(d)));expected=[]
    for values in permutations(v,len(u)):
        mapping=dict(zip(u,values))
        if all(''.join(mapping[c] for c in word) in d for word in q):expected.append([[c,mapping[c]] for c in u])
    assert r['status']=='COMPLETE' and r['partial_keys']==sorted(expected);toy.append(dict(queries=q,dictionary=d,result=r))
assert len(toy)==p['toy_cases'];dump(o/'complete_finite_table_cases.json',toy);dump(o/'qualification_before_full.json',dict(status='pass',cases=len(toy),before_full_source_solving=True));full=[]
for case in load('results/E536/v1/prepared_cases.json'):
    identity=case['identity'];t=time.monotonic()
    if t-start>p['phase_seconds']:full.append(dict(identity=identity,status='CENSORED_PHASE_TIME'));continue
    try:
        child=subprocess.run([sys.executable,'-X','utf8','tools/solve_E537_worker.py',identity],capture_output=True,timeout=p['child_seconds']);(o/f'{identity}_stdout.txt').write_bytes(child.stdout);(o/f'{identity}_stderr.txt').write_bytes(child.stderr)
        if child.returncode:full.append(dict(identity=identity,status='REFUSED_WORKER'));continue
    except subprocess.TimeoutExpired as e:
        (o/f'{identity}_stderr.txt').write_bytes(e.stderr or b'');full.append(dict(identity=identity,status='CENSORED_EXTERNAL_CHILD_TIME'));continue
    raw=load(o/f'{identity}_raw_result.json');bridge=load(f'results/E536/v1/{identity}_adapter_bridge.json');ci={c:u for u,c in bridge['cipher_bridge']};pi={c:v for v,c in bridge['plain_bridge']};keys=sorted([[[ci[c],pi[v]] for c,v in sorted(k,key=lambda pair:ci[pair[0]])] for k in raw['partial_keys']]);dump(o/f'{identity}_decoded_raw_keys.json',keys)
    expected=load(f'results/E536/v1/{identity}_decoded_raw_keys.json');match=keys==expected
    if raw['status']=='COMPLETE':assert match
    row=dict(identity=identity,status=raw['status'],keys=len(keys),nodes=raw['nodes'],propagation_passes=raw['propagation_passes'],same_as_frozen_producer=match,seconds=time.monotonic()-t);full.append(row);dump(o/'progress.json',dict(completed=len(full),total=14,seconds=time.monotonic()-start));print(row,flush=True)
dump(o/'summary.json',dict(status='execution_complete_with_caps_preserved',toy_cases=len(toy),cases=full,P1_all_complete_equal=all(r['status']=='COMPLETE' and r['same_as_frozen_producer'] for r in full),seconds=time.monotonic()-start,no_new_source_or_native_inference=True))
