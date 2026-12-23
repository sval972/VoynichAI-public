from pathlib import Path
import sys,time,itertools,subprocess,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.segmented_lexical_adapter import adapt,decode_key,encoder_consistency
from tools.E376_joint_lexical_constraints import solve
p=load('data/metadata/E533_preregistration.json');verify_bindings(p['bindings']);assert unicodedata.unidata_version==p['Unicode_version'];o=Path('results/E533/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_segmented_lexical_adapter','tests.test_E468_unit_views'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 17 tests' in q.stderr;pool=['a','b','a\u0301','b\u0301','ab','ba','a\u0301b','ba\u0301'];templates=[[[0]],[[0,1],[1,0]],[[0,0],[0,1]],[[0,1,0]]];cases=[]
for mask in range(256):
 vocabulary=[w for i,w in enumerate(pool) if mask>>i&1]
 for ti,encoded in enumerate(templates):
  assert time.monotonic()-start<120;a=adapt(encoded,vocabulary,'BASE_MARK');r=solve(a['queries'],a['dictionary'],1000,100000);assert r['status']=='COMPLETE';keys=[decode_key(a,k) for k in r['partial_keys']];cases.append(dict(mask=mask,template=ti,encoded=encoded,vocabulary=vocabulary,adapter=a,result=r,decoded_unit_keys=keys))
assert len(cases)==1024;dump(o/'complete_toy_adapter_cases.json',cases);source=load('results/E498/v1/case_0.json');rows=[]
for c in load('results/E522/v1/candidate_and_order_control_inputs.json')[:82]:
 checks=encoder_consistency(source['input']['encoded'],c['key'],'BASE_MARK');bad=[r for r in checks if not r['consistent']];rows.append(dict(identity=c['identity'],provenance=c['provenance'],consistent_words=len(checks)-len(bad),total_words=len(checks),all_encoder_consistent=not bad,inconsistent_word_rows=bad))
dump(o/'known_key_encoder_consistency_diagnostic.json',rows);a=next(r for r in rows if r['identity']=='ORACLE_TRUTH');b=next(r for r in rows if r['identity']=='ORACLE_COUNTERMODEL');summary=dict(status='pass_execution',toy_cases=1024,toy_complete_solutions=sum(len(c['decoded_unit_keys']) for c in cases),known_key_identities=82,P1='SUPPORTED' if a['all_encoder_consistent'] and b['all_encoder_consistent'] else 'FAIL',P2='SUPPORTED' if all(not r['all_encoder_consistent'] for r in rows if r['identity'].startswith('INFERRED_')) else 'FAIL',known_predicates=82*718,body_seconds=time.monotonic()-start,extra_family_assumption_known_generator_only=True,no_full_source_key_inferred_yet=True);dump(o/'summary.json',summary);print(summary,flush=True)
