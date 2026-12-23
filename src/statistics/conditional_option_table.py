"""Exact conditional OR-group cylinders using qualified query enumeration.

A table is a union of partial-key extensions, not a shared solution to other
groups. An already bound supporting word gives the whole base cylinder.
"""
import time
from src.statistics.query_key_enumeration import enumerate_query_keys

def build_table(spec,group_index,bindings,max_nodes=100000,max_keys=1000,
                pair_seconds=.25,table_seconds=30,max_rows=100000):
    start=time.monotonic();key=dict(bindings);units=spec['unit_inventory'];alphabet=set(spec['atom_alphabet']);L=spec['max_codeword_length']
    if len(key)!=len(bindings) or len(key)!=len(set(key.values())) or not set(key)<=set(units) or any(type(u) is not int or type(v) is not str or not 1<=len(v)<=L or not set(v)<=alphabet for u,v in key.items()):raise ValueError('Original injective base bindings required')
    if L not in [1,2] or type(group_index) is not int or not 0<=group_index<len(spec['observed_option_groups']) or not 0<table_seconds<=600 or not 1<=max_rows<=100000:raise ValueError('Bounded table request required')
    words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_option_groups'][group_index]),key=lambda r:(len(r),r));base_hits=[[j,i] for j,raw in enumerate(raws) for i,w in enumerate(words) if set(w)<=set(key) and ''.join(key[u] for u in w)==raw]
    if base_hits:return dict(status='COMPLETE',whole_base_cylinder_supported=True,base_supports=base_hits,rows=[dict(bindings=[],supports=base_hits)],pair_ledger=[],length_filtered_pairs=0,unexamined_pairs_covered_by_base_witness=True,seconds=time.monotonic()-start)
    fixed=[[[u],key[u]] for u in sorted(key)];rows={};ledger=[];filtered=0;censored=False;stop=None
    for j,raw in enumerate(raws):
        for i,w in enumerate(words):
            low=sum(len(key[u]) if u in key else 1 for u in w);high=sum(len(key[u]) if u in key else L for u in w)
            if not low<=len(raw)<=high:filtered+=1;continue
            if time.monotonic()-start>=table_seconds:stop='TABLE_TIME_CAP';censored=True;break
            if len(fixed)+1>32 or len(w)>32 or len(raw)>64 or len(fixed)+len(w)>256:censored=True;ledger.append(dict(raw_index=j,word_index=i,status='UNSUPPORTED_SCOPE',complete=False,stop_reason='QUERY_SCOPE',nodes=0));continue
            r=enumerate_query_keys(unit_inventory=units,atom_alphabet=spec['atom_alphabet'],queries=fixed+[[list(w),raw]],max_codeword_length=L,max_nodes=max_nodes,max_keys=max_keys,max_seconds=min(pair_seconds,max(.000001,table_seconds-(time.monotonic()-start))))
            ledger.append(dict(raw_index=j,word_index=i,status=r['ordinary_answer'],complete=r['enumeration_complete'],stop_reason=r['stop_reason'],nodes=r['nodes']));censored|=not r['enumeration_complete']
            for b in r['bindings']:
                full=dict(b);assert all(full[u]==v for u,v in key.items());extra=tuple(sorted((u,v) for u,v in full.items() if u not in key))
                if extra not in rows and len(rows)>=max_rows:stop='TABLE_ROW_CAP';censored=True;ledger[-1].update(complete=False,stop_reason='TABLE_ROW_CAP');break
                rows.setdefault(extra,[]).append([j,i])
            if stop:break
        if stop:break
    return dict(status='CENSORED' if censored else 'COMPLETE',whole_base_cylinder_supported=False,base_supports=[],rows=[dict(bindings=[list(p) for p in k],supports=sorted(set(map(tuple,v)))) for k,v in sorted(rows.items())],pair_ledger=ledger,length_filtered_pairs=filtered,stop_reason=stop,seconds=time.monotonic()-start,nonempty_table_not_a_shared_all_group_solution=True)
