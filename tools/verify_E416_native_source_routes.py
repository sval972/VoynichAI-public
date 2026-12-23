from pathlib import Path
from dataclasses import asdict
import sys,time,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.atomic_units import UnitMap
verify_bindings(load('data/metadata/E416_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E416_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E416/v1');start=time.perf_counter();voc=load('results/E377/v1/fitting_vocabularies.json');relations=load('results/E413/v1/source_relations.json');summaries=load(R/'all_run_summaries.json');total_roots=0;total_nodes=0;total_subruns=0;table=[]
def signature(answer):return tuple(tuple(z) for z in answer['key']),tuple(tuple(z) for z in answer['routes']),tuple(answer['plaintext_words'])
def source_routes(word,rules):
    stack=[('',())];found=[]
    while stack:
        rendered,codes=stack.pop()
        for rule in rules:
            text=rendered+rule['spelling'];route=codes+(rule['code'],)
            if text==word:found.append(route)
            elif word.startswith(text):stack.append((text,route))
    return sorted(found)
def pattern_same(route,word):return len(route)==len(word) and all((route[a]==route[b])==(word[a]==word[b]) for a in range(len(route)) for b in range(a))
for source_index,path in enumerate(reg['sources']):
    mapper=UnitMap.read(path);rules=[asdict(z) for z in mapper.rules];lookup={z['word']:z['result'] for z in relations[source_index]['graphs']};canonical=[mapper.encode(q)[0] for q in reg['queries']]
    for view,types in zip(reg['views'],reg['source_types']):
        rid=str(source_index)+'_'+view;saved=readgz(R/(rid+'.jsonl.gz'))[0];output=saved['output'];words=sorted({z['word'] for z in voc[view]});assert len(words)==types and saved['source']==path and saved['view']==view and saved['rules']==rules and saved['run_id']==rid and output['queries']==reg['queries'];assert output['parse_graphs']==[lookup[q] for q in reg['queries']]
        for query,graph in zip(reg['queries'],output['parse_graphs']):assert sorted(tuple(z) for z in graph['code_sequences'])==source_routes(query,rules)
        combinations=list(itertools.product(*(z['code_sequences'] for z in output['parse_graphs'])));assert len(combinations)==16;answer_set={signature(a) for a in output['answers']};assert len(answer_set)==len(output['answers'])==output['answer_count'];independent=set();collected=set();nodes=0;root_count=0
        for i,run in enumerate(output['subruns']):
            assert run['routes']==list(combinations[i]);routes=run['routes'];sub=run['output'];units=sorted({u for route in routes for u in route});encoding={u:chr(0xe000+j) for j,u in enumerate(units)};assert sub['unit_queries']==routes and sub['unit_encoding']==[list(z) for z in encoding.items()] and sub['encoded_queries']==[''.join(encoding[u] for u in route) for route in routes];roots=[[word for word in words if pattern_same(route,word)] for route in routes];assert roots==sub['root_domains'] and list(map(len,roots))==sub['raw_result']['root_candidate_counts'];root_count+=sum(map(len,roots));nodes+=sub['raw_result']['nodes'];assert sub['key_count']==len(sub['keys'])==len(sub['literal_outputs'])==sub['raw_result']['solution_count_found'] and sub['raw_result']['partial_keys']==[[[encoding[u],cp] for u,cp in key] for key in sub['keys']]
            for key,reading in zip(sub['keys'],sub['literal_outputs']):
                m=dict(key);assert key==sorted(key) and len(m)==len(key)==len(set(m.values())) and set(m)==set(units) and all(len(cp)==1 for cp in m.values()) and reading==[''.join(m[u] for u in route) for route in routes] and all(w in words for w in reading);collected.add((tuple(tuple(z) for z in key),tuple(tuple(z) for z in routes),tuple(reading)))
            found=set();order=sorted(range(6),key=lambda j:(len(roots[j]),j))
            def join(depth,mapping):
                global total_nodes
                total_nodes+=1
                if total_nodes%128==0:assert time.perf_counter()-start<600
                if depth==6:found.add(tuple(sorted(mapping.items())));return
                j=order[depth]
                for word in roots[j]:
                    proposed=dict(zip(routes[j],word));merged=dict(mapping);merged.update(proposed)
                    if any(u in mapping and mapping[u]!=cp for u,cp in proposed.items()) or len(set(merged.values()))!=len(merged):continue
                    join(depth+1,merged)
            join(0,{})
            keys={tuple(tuple(z) for z in key) for key in sub['keys']}
            if sub['status']=='COMPLETE':assert keys==found
            else:assert keys<=found
            for key in found:
                m=dict(key);independent.add((key,tuple(tuple(z) for z in routes),tuple(''.join(m[u] for u in route) for route in routes)))
            total_subruns+=1
        assert nodes==output['nodes'] and collected==answer_set and output['distinct_keys_found']==len({z[0] for z in answer_set}) and output['distinct_readings_found']==len({z[2] for z in answer_set})
        complete=output['status']=='COMPLETE'
        if complete:assert len(output['subruns'])==16 and answer_set==independent and output['censor_reason'] is None
        else:assert answer_set<=independent and output['censor_reason'] is not None
        assert output['no_match_certified']==(complete and not answer_set) and output['unique_full_answer_certified']==(complete and len(answer_set)==1) and output['unique_reading_certified']==(complete and len({z[2] for z in answer_set})==1) and output['unique_key_certified']==(complete and len({z[0] for z in answer_set})==1) and output['historical_truth']==output['intrinsic_unit_truth']=='UNKNOWN'
        old=readgz('results/E414/v1/'+rid+'.jsonl.gz')[0]['output'];canonical_subrun=next(z for z in output['subruns'] if z['routes']==canonical);assert old==canonical_subrun['output']
        if complete:
            for key,reading in zip(old['keys'],old['literal_outputs']):assert (tuple(tuple(z) for z in key),tuple(tuple(z) for z in canonical),tuple(reading)) in answer_set
        summary=summaries[len(table)];assert summary['run_id']==rid and summary['status']==output['status'] and summary['answers']==len(answer_set) and summary['keys']==len({z[0] for z in answer_set}) and summary['readings']==len({z[2] for z in answer_set});total_roots+=root_count;table.append(dict(run_id=rid,status=output['status'],answers=len(answer_set),distinct_keys=len({z[0] for z in answer_set}),distinct_readings=len({z[2] for z in answer_set}),subruns=len(output['subruns']),local_roots=root_count,independent_fullset_match=complete));dump(R/'auditor_progress.json',dict(completed=len(table),subruns=total_subruns,local_roots=total_roots,independent_join_nodes=total_nodes,seconds=time.perf_counter()-start));print(table[-1],flush=True)
assert len(table)==8 and time.perf_counter()-start<600;dump(R/'independent_validation.json',dict(status='pass',native_runs=8,fixed_route_subruns=total_subruns,local_roots=total_roots,independent_join_nodes=total_nodes,all_complete_fullsets_equal_independent_root_joins=all(z['independent_fullset_match'] for z in table),canonical_outputs_identical_to_E414=True,predictions={k:'PASS' for k in ['S1','S2','S3','S4','S5']},table=table,no_source_tokenization_or_protected_change=True,seconds=time.perf_counter()-start));print(load(R/'independent_validation.json'))
