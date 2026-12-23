from pathlib import Path
import sys,time,unittest,itertools,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E406_prefix_free_blocks import solve
from tools.E376_joint_lexical_constraints import solve as single
reg=load('data/metadata/E406_preregistration.json');verify_bindings(reg['bindings'])
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_E406_prefix_free_blocks');test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful() and test.testsRun==11
R=Path('results/E406/v1');assert not R.exists();R.mkdir(parents=True);start=time.perf_counter()
strings=[''.join(z) for n in range(1,4) for z in itertools.product('xy',repeat=n)]
plain=[''.join(z) for n in range(1,3) for z in itertools.product('AB',repeat=n)]
queries=list(itertools.combinations(strings,2));dictionaries=[[w for i,w in enumerate(plain) if mask>>i&1] for mask in range(1,64)]
dump(R/'domain.json',dict(cipher_strings=strings,plaintext_types=plain,query_pairs=queries,dictionaries=dictionaries,maximum_lengths=[1,2,3]))
dump(R/'fixtures.json',dict(tests=11,errors=0,failures=0));count=0;expanded=0;baseline_checks=0;nesting_checks=0
with gzip.open(R/'all_cases.jsonl.gz','xt',encoding='utf8') as f:
    for pair in queries:
        for words in dictionaries:
            previous=set()
            for maximum in [1,2,3]:
                result=solve(pair,words,maximum);assert result['status']=='COMPLETE'
                keys={tuple(tuple(z) for z in s['key']) for s in result['solutions']}
                if maximum==1:
                    ref=single(pair,words);assert ref['status']=='COMPLETE';assert keys=={tuple(tuple(z) for z in k) for k in ref['partial_keys']};baseline_checks+=1
                else:
                    assert previous<=keys;nesting_checks+=1
                    if keys-previous:expanded+=1
                previous=keys;f.write(json.dumps(dict(case=count,queries=list(pair),words=words,maximum=maximum,result=result),ensure_ascii=False,separators=(',',':'))+'\n');count+=1
                if count%500==0:
                    f.flush();dump(R/'producer_checkpoint.json',dict(completed_cases=count,seconds=time.perf_counter()-start))
                if time.perf_counter()-start>180:
                    f.flush();dump(R/'incomplete.json',dict(completed_cases=count,reason='180secondcap'));sys.exit(2)
caps=[solve(['x'],['A','B'],3,solution_cap=1),solve(['x'],['A','B'],3,node_cap=1),solve(['xy'],['A','B','AB','BA'],3,node_cap=2)]
assert all(z['status']=='CENSORED' and not z['unique_only_if_complete'] and not z['no_match_only_if_complete'] for z in caps);dump(R/'capped_controls.json',caps)
assert count==17199 and baseline_checks==5733 and nesting_checks==11466 and expanded>0
assert sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_cap_bytes']
dump(R/'producer_summary.json',dict(status='complete_pending_oracle',cases=count,single_character_equivalences=baseline_checks,nesting_checks=nesting_checks,strict_expansion_cases=expanded,capped_controls=3,seconds=time.perf_counter()-start,artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file()),no_native_or_corpus_exposure=True));print(load(R/'producer_summary.json'))
