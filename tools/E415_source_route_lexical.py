import itertools,time
from tools.E413_unit_parse_relation import relation
from tools.E414_atomic_unit_lexical import solve_units
def signature(answer):return (tuple(tuple(z) for z in answer['key']),tuple(tuple(z) for z in answer['routes']),tuple(answer['plaintext_words']))
def solve_routes(queries,rules,words,combination_cap=100000,solution_cap=50000,node_cap=500000,path_cap=10000,graph_cap=10000,seconds_cap=30):
    if not isinstance(queries,(list,tuple)) or not queries or any(not isinstance(q,str) or not q for q in queries) or len(set(queries))!=len(queries):raise ValueError('Distinct literal nonempty query strings required')
    if any(type(v) is not int or v<1 for v in [combination_cap,solution_cap,node_cap,path_cap,graph_cap]):raise ValueError('Positive integer budgets required')
    if isinstance(seconds_cap,bool) or not isinstance(seconds_cap,(int,float)) or seconds_cap<=0:raise ValueError('Positive time budget required')
    start=time.perf_counter();graphs=[relation(q,rules,path_cap,graph_cap) for q in queries];censored=any(z['status']!='COMPLETE' for z in graphs);reason='parse_graph_or_paths' if censored else None;runs=[];found={};nodes=0
    for routes in itertools.product(*(z['code_sequences'] for z in graphs)):
        if len(runs)>=combination_cap:censored=True;reason='route_combinations';break
        if time.perf_counter()-start>seconds_cap:censored=True;reason='seconds_between_subruns';break
        if nodes>=node_cap or len(found)>=solution_cap:censored=True;reason='global_nodes_or_solutions';break
        output=solve_units(routes,words,solution_cap-len(found),node_cap-nodes);nodes+=output['raw_result']['nodes'];runs.append(dict(routes=[list(z) for z in routes],output=output))
        for key,reading in zip(output['keys'],output['literal_outputs']):
            answer=dict(key=key,routes=[list(z) for z in routes],plaintext_words=reading);found[signature(answer)]=answer
        if output['status']=='CENSORED':censored=True;reason='fixed_route_subrun';break
    answers=[found[k] for k in sorted(found)];complete=not censored;keys={tuple(tuple(z) for z in a['key']) for a in answers};readings={tuple(a['plaintext_words']) for a in answers}
    return dict(status='COMPLETE' if complete else 'CENSORED',queries=list(queries),parse_graphs=graphs,subruns=runs,answers=answers,answer_count=len(answers),distinct_keys_found=len(keys),distinct_readings_found=len(readings),nodes=nodes,censor_reason=reason,no_match_certified=complete and not answers,unique_key_certified=complete and len(keys)==1,unique_reading_certified=complete and len(readings)==1,unique_full_answer_certified=complete and len(answers)==1,historical_truth='UNKNOWN',intrinsic_unit_truth='UNKNOWN',seconds=time.perf_counter()-start)
