from pathlib import Path
import sys,time,gzip,json,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E406_forward_oracle import keys,forward,canonical
reg=load('data/metadata/E406_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E406_audit_freeze_v1.json')['bindings']);R=Path('results/E406/v1');start=time.perf_counter();domain=load(R/'domain.json')
strings=[''.join(z) for n in [1,2,3] for z in itertools.product('xy',repeat=n)];plain=[''.join(z) for n in [1,2] for z in itertools.product('AB',repeat=n)];pairs=list(itertools.combinations(strings,2));dictionaries=[[w for i,w in enumerate(plain) if mask&(1<<i)] for mask in range(1,64)]
assert domain==dict(cipher_strings=strings,plaintext_types=plain,query_pairs=[list(z) for z in pairs],dictionaries=dictionaries,maximum_lengths=[1,2,3])
catalog={m:keys(m) for m in [1,2,3]};cache={};rootcache={};count=0;expanded=0;prior={};roots_checked=0
for pair in pairs:
    for maximum in [1,2,3]:
        cache[pair,maximum]=[r for key in catalog[maximum] if (r:=forward(pair,key)) is not None]
for q in strings:
    for maximum in [1,2,3]:rootcache[q,maximum]=[r for key in catalog[maximum] if (r:=forward([q],key)) is not None]
with gzip.open(R/'all_cases.jsonl.gz','rt',encoding='utf8') as f:
    for pair in pairs:
        for words in dictionaries:
            previous=set()
            for maximum in [1,2,3]:
                row=json.loads(next(f));assert row['case']==count and row['queries']==list(pair) and row['words']==words and row['maximum']==maximum
                got=row['result'];assert got['status']=='COMPLETE' and got['queries']==list(pair) and got['dictionary_types']==len(words) and got['maximum_unit_length']==maximum
                expected=[s for s in cache[pair,maximum] if all(w in words for w in s['plaintext_words'])]
                assert canonical(got['solutions'])==canonical(expected) and got['solution_count_found']==len(expected)
                assert got['unique_only_if_complete']==(len(expected)==1) and got['no_match_only_if_complete']==(len(expected)==0)
                for i,q in enumerate(pair):
                    root=[dict(key=s['key'],segmentations=s['segmentations'],plaintext_words=s['plaintext_words']) for s in rootcache[q,maximum] if s['plaintext_words'][0] in words]
                    observed=[dict(key=s['key'],segmentations=[s['units']],plaintext_words=[s['plaintext']]) for s in got['root_domains'][i]]
                    assert canonical(observed)==canonical(root) and got['root_candidate_counts'][i]==len(root);roots_checked+=1
                current={tuple(tuple(z) for z in s['key']) for s in expected}
                if maximum>1:
                    assert previous<=current
                    if current-previous:expanded+=1
                previous=current;count+=1
                if count%500==0:dump(R/'auditor_checkpoint.json',dict(completed_cases=count,seconds=time.perf_counter()-start))
                assert time.perf_counter()-start<180
    assert f.read()==''
summary=load(R/'producer_summary.json');assert count==17199 and summary['strict_expansion_cases']==expanded==1998 and summary['single_character_equivalences']==5733 and summary['nesting_checks']==11466
caps=load(R/'capped_controls.json');assert len(caps)==3 and all(z['status']=='CENSORED' and not z['unique_only_if_complete'] and not z['no_match_only_if_complete'] for z in caps)
dump(R/'independent_validation.json',dict(status='pass',exact_cases=count,complete_solution_sets_and_root_domains_exact=True,root_domains_checked=roots_checked,independent_forward_key_catalog_counts={str(m):len(k) for m,k in catalog.items()},strict_expansion_cases=expanded,predictions={k:'PASS' for k in ['Q1','Q2','Q3','Q4','Q5']},producer_E376_equivalence_checks=5733,full_search_node_trace_not_independently_replayed=True,no_native_or_corpus_exposure=True,seconds=time.perf_counter()-start));print(load(R/'independent_validation.json'))
