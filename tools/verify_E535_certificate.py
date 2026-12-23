from pathlib import Path
from itertools import permutations
from collections import Counter
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E535_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E535_output_binding_v1.json')['bindings']);o=Path('results/E535/v1');start=time.monotonic();rows=load(o/'complete_finite_cases.json');assert len(rows)==15332;counts=Counter();permutation_count=0
for row in rows:
    q,d=row['queries'],row['dictionary'];r=row['result'];counts['cases']+=1
    if len(q)!=len(d):assert r['status']=='REFUSED_UNEQUAL_WORD_TYPE_COUNTS' and 'keys' not in r;counts['outside_domain_refused']+=1;continue
    qu=sorted(set(''.join(q)));du=sorted(set(''.join(d)));expected=[]
    if len(qu)==len(du):
        for values in permutations(du):
            permutation_count+=1;key=dict(zip(qu,values))
            if {''.join(key[c] for c in word) for word in q}==set(d):expected.append([[u,key[u]] for u in qu])
    assert r['complete'] and r['keys']==sorted(expected)
    counts['complete_in_domain']+=1;counts['complete_key_occurrences']+=len(expected)
    for u,v in r.get('forced_singleton_pairs',[]):assert all(dict(k)[u]==v for k in expected)
    trace=r.get('rounds',[])
    assert all(a['word_colors']<=b['word_colors'] and a['unit_colors']<=b['unit_colors'] for a,b in zip(trace,trace[1:]))
full=[]
for identity in ['CANONICAL','HASH_00','HASH_01','HASH_02']:
    r=load(o/f'{identity}_certificate.json');bridge=load(f'results/E534/v1/{identity}_adapter_bridge.json');c={b:a for a,b in bridge['cipher_bridge']};v={b:a for a,b in bridge['plain_bridge']}
    assert r['complete'];raw=sorted([[[c[u],v[w]] for u,w in sorted(key,key=lambda pair:c[pair[0]])] for key in r['keys']]);assert raw==load(f'results/E534/v1/{identity}_decoded_raw_unit_keys.json')
    for u,w in r['forced_singleton_pairs']:assert all(dict(key)[u]==w for key in r['keys'])
    sizes=Counter(len(cl['query_units']) for cl in r['classes']);full.append(dict(presentation=identity,P1_complete_keys_match=True,P2_217_singletons_one_pair=(sizes=={1:217,2:1}),class_size_counts=dict(sizes),partition_bound=r['partition_bijection_bound']))
dump(o/'independent_certificate_audit.json',dict(status='pass',finite_counts=dict(counts),direct_bijections_checked=permutation_count,presentations=full,full_completeness_reference='E534 independent complete relation join; not a new independently inferred source set',no_production_refinement_import=True,seconds=time.monotonic()-start))
