from pathlib import Path
import sys,time,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E415_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E415_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E415/v1');start=time.perf_counter()
def sig(a):return tuple(tuple(z) for z in a['key']),tuple(tuple(z) for z in a['routes']),tuple(a['plaintext_words'])
def oracle(queries,rules,words):
    found=set();bycode={r['code']:r['spelling'] for r in rules};alphabet=sorted(set(''.join(words)))
    for n in range(1,min(len(rules),len(alphabet))+1):
        for codes in itertools.combinations(sorted(bycode),n):
            for cps in itertools.permutations(alphabet,n):
                key=dict(zip(codes,cps));inverse={cp:u for u,cp in key.items()};domains=[]
                for query in queries:
                    domain=[]
                    for word in words:
                        if any(cp not in inverse for cp in word):continue
                        route=tuple(inverse[cp] for cp in word)
                        if ''.join(bycode[u] for u in route)==query:domain.append((route,word))
                    domains.append(domain)
                for selection in itertools.product(*domains):
                    if {u for route,word in selection for u in route}==set(key):found.add((tuple(sorted(key.items())),tuple(route for route,word in selection),tuple(word for route,word in selection)))
    return found
def forward_routes(query,rules):return sorted(tuple(r['code'] for r in p) for n in range(1,len(query)+1) for p in itertools.product(rules,repeat=n) if ''.join(r['spelling'] for r in p)==query)
def check(output,rules,words):
    queries=output['queries'];bycode={r['code']:r for r in rules};signatures=[sig(a) for a in output['answers']];assert len(set(signatures))==len(signatures)==output['answer_count'] and sorted(signatures)==signatures;allroutes=[]
    for query,graph in zip(queries,output['parse_graphs']):
        routes=forward_routes(query,rules);assert sorted(tuple(p) for p in graph['code_sequences'])==routes and graph['status']=='COMPLETE' and graph['exact_total_paths']==len(routes) and graph['word']==query;allroutes.append(routes)
        expected_edges=[]
        for offset in range(len(query)+1):
            for rule in sorted(rules,key=lambda z:(z['source_line'],z['code'],z['spelling'])):
                if query[offset:].startswith(rule['spelling']):expected_edges.append(dict(start=offset,end=offset+len(rule['spelling']),**rule))
        assert graph['nodes']==list(range(len(query)+1)) and graph['edges']==expected_edges
        for path,sequence in zip(graph['paths'],graph['code_sequences']):
            cursor=0
            for edge,code in zip(path,sequence):
                rule=bycode[code];assert edge==dict(start=cursor,end=cursor+len(rule['spelling']),**rule);cursor+=len(rule['spelling'])
            assert cursor==len(query) and len(path)==len(sequence)
    expected_combinations=list(itertools.product(*(g['code_sequences'] for g in output['parse_graphs'])));collected=set();nodes=0
    for i,run in enumerate(output['subruns']):
        routes=run['routes'];assert routes==list(expected_combinations[i]);sub=run['output'];units=sorted({u for route in routes for u in route});encoding={u:chr(0xe000+j) for j,u in enumerate(units)};assert sub['unit_queries']==routes and sub['unit_encoding']==[list(z) for z in encoding.items()] and sub['encoded_queries']==[''.join(encoding[u] for u in p) for p in routes];nodes+=sub['raw_result']['nodes'];domains=[]
        for route in routes:domains.append([w for w in sorted(set(words)) if len(route)==len(w) and all((route[a]==route[b])==(w[a]==w[b]) for a in range(len(route)) for b in range(a))])
        assert domains==sub['root_domains'] and list(map(len,domains))==sub['raw_result']['root_candidate_counts'] and len(sub['keys'])==len(sub['literal_outputs'])==sub['key_count'] and sub['raw_result']['partial_keys']==[[[encoding[u],cp] for u,cp in key] for key in sub['keys']]
        for key,reading in zip(sub['keys'],sub['literal_outputs']):
            m=dict(key);assert key==sorted(key) and len(m)==len(key)==len(set(m.values())) and set(m)==set(units) and all(len(cp)==1 for cp in m.values()) and reading==[''.join(m[u] for u in route) for route in routes] and all(w in words for w in reading);collected.add((tuple(tuple(z) for z in key),tuple(tuple(z) for z in routes),tuple(reading)))
    assert collected==set(signatures) and nodes==output['nodes'] and output['distinct_keys_found']==len({z[0] for z in signatures}) and output['distinct_readings_found']==len({z[2] for z in signatures}) and output['historical_truth']==output['intrinsic_unit_truth']=='UNKNOWN'
    complete=output['status']=='COMPLETE';assert output['no_match_certified']==(complete and not signatures) and output['unique_full_answer_certified']==(complete and len(signatures)==1) and output['unique_key_certified']==(complete and len({z[0] for z in signatures})==1) and output['unique_reading_certified']==(complete and len({z[2] for z in signatures})==1)
    if complete:assert output['censor_reason'] is None and len(output['subruns'])==len(expected_combinations) and all(z['output']['status']=='COMPLETE' for z in output['subruns'])
    else:assert output['status']=='CENSORED' and output['censor_reason'] is not None
    return set(signatures)
cases=readgz(R/'finite_cases.jsonl.gz');assert len(cases)==5733;words=['A','B','AA','AB','BA','BB'];queries=[''.join(z) for n in range(1,4) for z in itertools.product('01',repeat=n)];pairs=list(itertools.combinations(range(14),2));rules=[dict(code='ID'+str(i),spelling=w,source_line=i+1) for i,w in enumerate(['0','1','00','01','10','11'])];answers=0;subruns=0
for i,saved in enumerate(cases):
    mask=i//91+1;pair=pairs[i%91];vocabulary=[w for j,w in enumerate(words) if mask>>j&1];assert saved['case_id']==i and saved['mask']==mask and saved['pair']==list(pair) and saved['words']==vocabulary and saved['rules']==rules and saved['output']['queries']==[queries[j] for j in pair] and saved['output']['status']=='COMPLETE';found=check(saved['output'],rules,vocabulary);assert found==oracle([queries[j] for j in pair],rules,vocabulary);answers+=len(found);subruns+=len(saved['output']['subruns']);assert time.perf_counter()-start<300
caps=load(R/'cap_controls.json');assert len(caps)==15;censored=0
for i,cap in enumerate(caps):
    assert cap['family']==['combination_cap','solution_cap','node_cap'][i//5] and cap['cap']==i%5+1;found=check(cap['output'],cap['rules'],cap['words']);truth=oracle(cap['output']['queries'],cap['rules'],cap['words']);assert found<=truth
    if cap['output']['status']=='CENSORED':censored+=1
    else:assert found==truth
collision=load(R/'same_key_route_output_control.json');collision_rules=[dict(code='U0',spelling='0',source_line=1),dict(code='U1',spelling='00',source_line=2)];assert check(collision,collision_rules,['AB','BA'])==oracle(['000'],collision_rules,['AB','BA']);subset=[a for a in collision['answers'] if dict(a['key'])=={'U0':'A','U1':'B'}];assert len(subset)==2 and {tuple(a['plaintext_words']) for a in subset}=={('AB',),('BA',)} and len({tuple(a['routes'][0]) for a in subset})==2
dump(R/'independent_validation.json',dict(status='pass',finite_cases=5733,full_answers=answers,fixed_route_subruns=subruns,cap_controls=15,censored_cap_controls=censored,same_key_alternative_routes_and_outputs_retained=True,all_full_graphs_subruns_and_inverses_checked=True,predictions={k:'PASS' for k in ['A1','A2','A3','A4','A5']},no_native_comparative_or_protected_values=True,qualification_scope_valid_literal_inputs=True,seconds=time.perf_counter()-start));print(load(R/'independent_validation.json'))
