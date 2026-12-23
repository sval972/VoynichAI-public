from pathlib import Path
from datetime import datetime,timezone
from itertools import permutations
import sys,unittest,io,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E744_cases import cases
from tests.test_boolean_path_key import TestBooleanPathKey
from src.statistics.relaxed_key_domains import RelaxedKeyDomains
from src.statistics.boolean_path_key import encode,solve,extract_key_path
for name in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E746_'+name+'.json')['bindings'])
out=Path('results/E746/v1');assert not out.exists();out.mkdir(parents=True);start=time.perf_counter()
s=io.StringIO();t=unittest.TextTestRunner(stream=s,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestBooleanPathKey));dump(out/'scientific_tests.json',dict(all_complete=t.wasSuccessful(),tests=t.testsRun,output=s.getvalue()));assert t.wasSuccessful()
totals=dict(cases=0,accepted_keys=0,full_map_queries=0,variables=0,clauses=0)
for c in cases():
    model=RelaxedKeyDomains(c['words'],c['rules'],c['alphabet']);prop=model.propagate(c['ciphertext']);graph=next(s['graph'] for s in prop['steps'] if s['kind']=='GRAPH')
    assert graph['complete'];m=max(c['ciphertext'])+1;enc=encode(graph,m,len(c['alphabet']),len(c['ciphertext']));blocks=[];calls=[];accepted=[]
    for iteration in range(101):
        if iteration==100:raise RuntimeError('Key cap: preserve partial case, no exact count')
        clauses=enc['clauses']+blocks;answer=solve(clauses,len(enc['variables']));calls.append(answer)
        if answer['status']!='SAT':break
        key,path=extract_key_path(enc,answer['model'],graph);assert key not in [a['mapping'] for a in accepted]
        accepted.append(dict(mapping=key,path=path));blocks.append([-enc['key_variables'][j][v] for j,v in enumerate(key)])
    assert calls[-1]['status']=='UNSAT','Source-free qualification censored'
    full=[]
    for key in permutations(range(len(c['alphabet'])),m):
        clauses=enc['clauses']+[[enc['key_variables'][j][v]] for j,v in enumerate(key)];answer=solve(clauses,len(enc['variables']));assert answer['status']!='CENSORED';full.append(dict(mapping=list(key),answer=answer))
    row=dict(case=c,graph_source='FIRST_COMPLETE_RELAXED_GRAPH_UNIFORM_INITIAL_DOMAINS',graph=graph,compiler_records=model.compiler.records,encoded=enc,enumeration_calls=calls,blocking_clauses=blocks,accepted=accepted,complete=True,exact_key_count=len(accepted),all_full_map_queries=full)
    savegz(out/(c['id']+'.jsonl.gz'),[row]);totals['cases']+=1;totals['accepted_keys']+=len(accepted);totals['full_map_queries']+=len(full);totals['variables']+=len(enc['variables']);totals['clauses']+=len(enc['clauses'])
    dump(out/'checkpoint.json',dict(utc=datetime.now(timezone.utc).isoformat(),last_complete_case=c['id'],**totals));assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<268435456
    print(dict(case=c['id'],variables=len(enc['variables']),clauses=len(enc['clauses']),keys=len(accepted)))
censors=[dict(name='DECISION',clauses=[[1,2]],variables=2,result=solve([[1,2]],2,max_decisions=0)),dict(name='TIME',clauses=[[1]],variables=1,result=solve([[1]],1,seconds_cap=0))];dump(out/'intentional_censors.json',censors)
dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,fixtures=t.testsRun,**totals,seconds=time.perf_counter()-start,source_free_only=True,natural_or_native_run=False,unsat_pending_independent_proof_check=True));print(totals)
