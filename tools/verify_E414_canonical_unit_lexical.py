from pathlib import Path
import sys,time,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.atomic_units import UnitMap
verify_bindings(load('data/metadata/E414_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E414_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E414/v1');start=time.perf_counter()
def same_pattern(a,b):return len(a)==len(b) and all((a[i]==a[j])==(b[i]==b[j]) for i in range(len(a)) for j in range(i))
def keyset(keys):return {tuple(tuple(z) for z in key) for key in keys}
def check(output,queries,words):
    units=sorted({u for q in queries for u in q});encoding={u:chr(0xe000+i) for i,u in enumerate(units)};encoded=[''.join(encoding[u] for u in q) for q in queries];assert output['unit_queries']==queries and output['unit_encoding']==[list(z) for z in encoding.items()] and output['encoded_queries']==encoded
    roots=[[w for w in sorted(set(words)) if same_pattern(q,w)] for q in queries];assert roots==output['root_domains'];raw=output['raw_result'];assert raw['query_words']==encoded and raw['dictionary_types']==len(set(words)) and raw['root_candidate_counts']==[len(z) for z in roots] and raw['used_cipher_characters']==list(encoding.values()) and raw['unused_characters_not_assigned']
    assert output['key_count']==len(output['keys'])==raw['solution_count_found'] and len(keyset(output['keys']))==len(output['keys']) and raw['partial_keys']==[[[encoding[u],cp] for u,cp in key] for key in output['keys']]
    for key,reading in zip(output['keys'],output['literal_outputs']):
        m=dict(key);assert key==sorted(key) and set(m)==set(units) and len(set(m.values()))==len(m) and all(len(cp)==1 for cp in m.values());assert reading==[''.join(m[u] for u in q) for q in queries] and all(w in words for w in reading)
    assert len(output['literal_outputs'])==len(output['keys']) and output['status']==raw['status'] and output['historical_truth']=='UNKNOWN';assert output['unique_key_certified']==(raw['status']=='COMPLETE' and len(output['keys'])==1) and output['no_match_certified']==(raw['status']=='COMPLETE' and not output['keys'])==raw['no_match_only_if_complete'];return roots
finite=readgz(R/'finite_cases.jsonl.gz');assert len(finite)==5733;unitwords=[list(z) for n in range(1,4) for z in itertools.product(['A1','Q1'],repeat=n)];pairs=list(itertools.combinations(range(14),2));universe=['A','B','AA','AB','BA','BB'];finite_keys=0
for i,saved in enumerate(finite):
    mask=i//91+1;pair=pairs[i%91];words=[w for j,w in enumerate(universe) if mask>>j&1];queries=[unitwords[j] for j in pair];assert saved['case_id']==i and saved['mask']==mask and saved['pair']==list(pair) and saved['words']==words and saved['output']['status']=='COMPLETE';check(saved['output'],queries,words);units=sorted({u for q in queries for u in q});truth=set()
    for cps in itertools.permutations('AB',len(units)):
        m=dict(zip(units,cps))
        if all(''.join(m[u] for u in q) in words for q in queries):truth.add(tuple(sorted(m.items())))
    assert keyset(saved['output']['keys'])==truth;finite_keys+=len(truth)
voc=load('results/E377/v1/fitting_vocabularies.json');summaries=load(R/'all_run_summaries.json');table=[];nodes=0;root_total=0
for source_index,path in enumerate(reg['sources']):
    mapper=UnitMap.read(path);queries=[mapper.encode(q)[0] for q in reg['queries']]
    for view,types in zip(reg['views'],reg['source_types']):
        rid=str(source_index)+'_'+view;saved=readgz(R/(rid+'.jsonl.gz'))[0];words={z['word'] for z in voc[view]};assert saved['run_id']==rid and saved['source']==path and saved['view']==view and saved['queries']==reg['queries'] and len(words)==types;output=saved['output'];roots=check(output,queries,words);root_total+=sum(map(len,roots));order=sorted(range(6),key=lambda j:(len(roots[j]),j));found=set()
        def join(depth,mapping):
            global nodes
            nodes+=1
            if nodes%128==0:assert time.perf_counter()-start<300
            if depth==6:found.add(tuple(sorted(mapping.items())));return
            j=order[depth]
            for word in roots[j]:
                proposed=dict(zip(queries[j],word));combined=dict(mapping);combined.update(proposed)
                if any(u in mapping and mapping[u]!=cp for u,cp in proposed.items()) or len(set(combined.values()))!=len(combined):continue
                join(depth+1,combined)
        join(0,{})
        if output['status']=='COMPLETE':assert found==keyset(output['keys'])
        else:assert keyset(output['keys'])<=found
        summary=summaries[len(table)];assert summary['run_id']==rid and summary['status']==output['status'] and summary['keys']==len(output['keys']) and summary['root_counts']==list(map(len,roots));table.append(dict(run_id=rid,status=output['status'],keys=len(output['keys']),independent_complete_join_keys=len(found),root_counts=list(map(len,roots))));print(table[-1],flush=True)
assert len(table)==8 and time.perf_counter()-start<300;pred={k:'PASS' for k in ['C1','C2','C3','C4','C5']};assert all(z['status']=='COMPLETE' for z in table);dump(R/'independent_validation.json',dict(status='pass',finite_cases=5733,finite_keys=finite_keys,all8_native_sets_equal_independent_fixed_order_root_join=True,native_root_candidates=root_total,independent_join_nodes=nodes,predictions=pred,table=table,protected_source_and_canonical_convention_unchanged=True,seconds=time.perf_counter()-start));print(load(R/'independent_validation.json'))
