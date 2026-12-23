"""Exact finite block joins using bitset compatibility, with explicit work caps."""
import time
from tools.E406_prefix_free_blocks import segmentations,extend,parse
from tools.E407_indexed_block_solver import pattern

def iter_segmentations(word,maximum):
    def rec(offset,route):
        if offset==len(word):
            yield tuple(route);return
        for size in range(1,min(maximum,len(word)-offset)+1):
            yield from rec(offset+size,route+[word[offset:offset+size]])
    yield from rec(0,[])

def solve(queries,words,maximum=3,solution_cap=50000,node_cap=500000,root_visit_cap=1000000,compatibility_cap=10000000,seconds_cap=30,progress=None):
    if not isinstance(queries,(list,tuple)) or not queries or any(not isinstance(q,str) or not q for q in queries) or len(set(queries))!=len(queries):raise ValueError('Distinct nonempty literal queries required')
    if not isinstance(words,(list,tuple,set,frozenset)) or any(not isinstance(w,str) or not w for w in words):raise ValueError('Literal dictionary types required')
    if any(type(v) is not int or v<1 for v in [maximum,solution_cap,node_cap,root_visit_cap,compatibility_cap]):raise ValueError('Positive exact integer limits required')
    if isinstance(seconds_cap,bool) or not isinstance(seconds_cap,(int,float)) or seconds_cap<=0:raise ValueError('Positive seconds cap required')
    start=time.perf_counter();vocabulary=sorted(set(words));index={}
    for w in vocabulary:index.setdefault(pattern(w),[]).append(w)
    domains=[];root_visits=0;work=0;nodes=0;found=set();censored=False;phase='root';reason=None
    class Cap(Exception):pass
    def check():
        nonlocal censored,reason
        if time.perf_counter()-start>seconds_cap:censored=True;reason='seconds';raise Cap()
    try:
        for q in queries:
            candidates=[];domains.append(candidates)
            for units in iter_segmentations(q,maximum):
                if root_visits>=root_visit_cap:censored=True;reason='root_visits';raise Cap()
                root_visits+=1
                if root_visits%256==0:check()
                distinct=set(units)
                if any(a!=b and b.startswith(a) for a in distinct for b in distinct):continue
                for w in index.get(pattern(units),[]):
                    key=extend(units,w,{});assert key is not None;candidates.append(dict(units=list(units),plaintext=w,key=[list(z) for z in sorted(key.items())]))
        if progress is not None:progress(dict(phase='roots_complete',root_candidate_counts=[len(d) for d in domains],root_visits=root_visits,root_domains=domains))
        check();phase='index';tables=[]
        for domain in domains:
            byunit={};byvalue={};bypair={};prefixcache={};allowedcache={}
            for i,candidate in enumerate(domain):
                bit=1<<i
                for u,cp in candidate['key']:
                    byunit[u]=byunit.get(u,0)|bit;byvalue[cp]=byvalue.get(cp,0)|bit;bypair[u,cp]=bypair.get((u,cp),0)|bit
                if i%256==0:check()
            tables.append(dict(full=(1<<len(domain))-1,unit=byunit,value=byvalue,pair=bypair,prefix=prefixcache,allowed=allowedcache))
        phase='join'
        def feasible(i,mapping):
            nonlocal work,censored,reason
            table=tables[i];mask=table['full']
            for u,cp in mapping.items():
                if work>=compatibility_cap:censored=True;reason='compatibility_intersections';raise Cap()
                work+=1
                if work%256==0:check()
                pair=(u,cp)
                if pair not in table['allowed']:
                    if u not in table['prefix']:
                        forbidden=0
                        for v,bits in table['unit'].items():
                            if u!=v and (u.startswith(v) or v.startswith(u)):forbidden|=bits
                        table['prefix'][u]=forbidden
                    conflicts=((table['unit'].get(u,0)|table['value'].get(cp,0)) & ~table['pair'].get(pair,0)) | table['prefix'][u]
                    table['allowed'][pair]=table['full'] & ~conflicts
                mask &= table['allowed'][pair]
                if not mask:break
            return mask
        def visit(remaining,mapping):
            nonlocal nodes,censored,reason
            if nodes>=node_cap:censored=True;reason='nodes';raise Cap()
            nodes+=1
            if nodes%256==0:check()
            if not remaining:
                found.add(tuple(sorted(mapping.items())))
                if len(found)>=solution_cap:censored=True;reason='solutions';raise Cap()
                return
            choices=[]
            for i in remaining:
                mask=feasible(i,mapping);choices.append((mask.bit_count(),i,mask))
            count,i,mask=min(choices,key=lambda z:(z[0],z[1]))
            while mask:
                bit=mask & -mask;j=bit.bit_length()-1;mask ^= bit;merged=dict(mapping);merged.update(domains[i][j]['key']);visit([r for r in remaining if r!=i],merged)
        visit(list(range(len(queries))),{})
    except Cap:pass
    solutions=[]
    for key in sorted(found):
        mapping=dict(key);routes=[parse(q,mapping) for q in queries];assert all(r is not None for r in routes);solutions.append(dict(key=[list(z) for z in key],segmentations=[list(r) for r in routes],plaintext_words=[''.join(mapping[u] for u in r) for r in routes]))
    result=dict(status='CENSORED' if censored else 'COMPLETE',solutions=solutions,solution_count_found=len(solutions),root_domains=domains,root_candidate_counts=[len(d) for d in domains],nodes=nodes,maximum_unit_length=maximum,queries=list(queries),dictionary_types=len(vocabulary),no_match_only_if_complete=not censored and not found,unique_only_if_complete=not censored and len(found)==1,unused_units_not_assigned=True)
    return dict(result=result,resource_accounting=dict(root_visits=root_visits,compatibility_intersections=work,phase_at_end=phase,censor_reason=reason,root_domains_complete=len(domains)==len(queries) and phase!='root',seconds=time.perf_counter()-start,index_lookup_cost_not_in_intersection_counter=True))
