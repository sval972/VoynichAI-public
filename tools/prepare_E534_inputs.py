from pathlib import Path
from datetime import datetime,timezone
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.segmented_lexical_adapter import adapt,decode_key
from src.statistics.lexical_surrogate_relabel import relabel
from tools.E376_joint_lexical_constraints import solve
p=load('data/metadata/E534_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E534/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_lexical_surrogate_relabel','tests.test_segmented_lexical_adapter'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 14 tests' in q.stderr;qualification=[]
for ci,c in enumerate(load('results/E533/v1/complete_toy_adapter_cases.json')):
 expected={tuple(map(tuple,k)) for k in c['decoded_unit_keys']}
 for seed in [0,1,2]:
  a=relabel(c['adapter'],seed);r=solve(a['queries'],a['dictionary'],1000,100000);keys=[decode_key(a,k) for k in r['partial_keys']];assert r['status']=='COMPLETE' and {tuple(map(tuple,k)) for k in keys}==expected;qualification.append(dict(case=ci,seed=seed,adapter=a,result=r,decoded_unit_keys=keys))
assert len(qualification)==3072;dump(o/'complete_relabel_qualification.json',qualification);inp=load('results/E498/v1/case_0.json')['input'];base=adapt(inp['encoded'],inp['vocabulary'],'BASE_MARK');dump(o/'canonical_adapter_bridge.json',base);presentations=[('CANONICAL',base)]+[(f'HASH_{seed:02d}',relabel(base,seed)) for seed in [0,1,2]];paths=[]
for identity,a in presentations:
 bridge=o/f'{identity}_adapter_bridge.json';core=o/f'{identity}_solver_input.json';dump(bridge,a);dump(core,dict(presentation=identity,queries=a['queries'],dictionary=a['dictionary'],solution_cap=p['solution_cap'],node_cap=p['node_cap'],no_truth_or_bridge_values_in_solver_input=True));paths.extend([bridge.as_posix(),core.as_posix()])
omitted=inp['actual_plaintext'][0];negative=adapt(inp['encoded'],[w for w in inp['vocabulary'] if w!=omitted],'BASE_MARK');proof=dict(omitted_literal_word=omitted,original_distinct_query_types=len(base['queries']),remaining_dictionary_types=len(negative['dictionary']),classification='COMPLETE_ZERO_BY_INJECTIVE_WORD_CARDINALITY' if len(negative['dictionary'])<len(base['queries']) else 'NO_CARDINALITY_REFUSAL',not_general_open_world_rejection=True);assert proof['classification']=='COMPLETE_ZERO_BY_INJECTIVE_WORD_CARDINALITY';dump(o/'missing_word_cardinality_diagnostic.json',proof)
target=Path('data/metadata/E534_solver_input_binding_v1.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_any_full_source_inference=True,bindings={s:sha(s) for s in paths+[str(o/'canonical_adapter_bridge.json'),str(o/'complete_relabel_qualification.json'),str(o/'fixtures.stderr.txt'),str(o/'missing_word_cardinality_diagnostic.json')]}));dump(o/'preparation_summary.json',dict(status='pass',source_free_relabel_cases=3072,full_presentations=4,encoded_occurrences=len(inp['encoded']),distinct_queries=len(base['queries']),dictionary_words=len(base['dictionary']),observed_cipher_units=len(base['cipher_bridge']),plaintext_unit_types=len(base['plain_bridge']),seconds=time.monotonic()-start));print(load(o/'preparation_summary.json'),flush=True)
