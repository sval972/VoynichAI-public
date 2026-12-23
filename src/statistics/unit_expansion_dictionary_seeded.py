"""Iterative shared-key inference with sound relaxed forward contradictions."""
from collections import OrderedDict
from src.statistics.partial_dictionary_relaxation import DictionaryRelaxation

def infer_seeded_forward(encoded,vocabulary,max_expansion=16,max_nodes=1000000,
                  max_word_checks=250000,max_solutions=128,max_gate_calls=200000,
                  gate_cache_entries=20000, initial_key=None):
    if any(type(v) is not int or v<1 for v in [max_expansion,max_nodes,max_word_checks,max_solutions,max_gate_calls]):raise ValueError('Positive integer search bounds required')
    if type(gate_cache_entries) is not int or gate_cache_entries<0:raise ValueError('Nonnegative cache bound required')
    if not encoded or any(not row or any(type(u) is not int or u<0 for u in row) for row in encoded):raise ValueError('Opaque integer unit words required')
    if any(type(w) is not str or not w for w in vocabulary):raise ValueError('Nonempty literal vocabulary required')
    seed=dict(initial_key) if initial_key is not None else {}
    present={u for row in encoded for u in row}
    if any(type(u) is not int or u<0 or u not in present or type(v) is not str or not 1<=len(v)<=max_expansion for u,v in seed.items()):raise ValueError('In-domain bounded literal seed key required')
    if len(seed)!=len(set(seed.values())):raise ValueError('Injective seed key required')
    words=sorted(set(vocabulary));wordset=set(words);unitsets=[frozenset(row) for row in encoded];repeats=[len(row)-len(s) for row,s in zip(encoded,unitsets)]
    # Only the forward-check view shares exact duplicate constraints; main search
    # retains every supplied occurrence and its original index/order.
    constraints=list(dict.fromkeys(tuple(row) for row in encoded));constraint_units=[sorted(set(row)) for row in constraints];affected={}
    for ci,units in enumerate(constraint_units):
        for u in units:affected.setdefault(u,[]).append(ci)
    gate=DictionaryRelaxation(words,max_expansion,gate_cache_entries);cache=OrderedDict();calls=0;hits=0;negatives=0;pruned=0;nodes=0;checks=0;solutions=[];seen=set();censored=False
    def forward(key,changed=None):
        nonlocal calls,hits,negatives,censored
        indices=range(len(constraints)) if changed is None else affected[changed]
        for ci in indices:
            relevant=tuple((u,key[u]) for u in constraint_units[ci] if u in key);cachekey=(ci,relevant)
            if cachekey in cache:
                hits+=1;possible=cache[cachekey];cache.move_to_end(cachekey)
            else:
                if calls>=max_gate_calls:censored=True;return None
                calls+=1;possible=gate.check(constraints[ci],dict(relevant))['classification']=='POSSIBLE_RELAXED'
                if not possible:negatives+=1
                if gate_cache_entries:
                    cache[cachekey]=possible
                    if len(cache)>gate_cache_entries:cache.popitem(last=False)
            if not possible:return False
        return True
    initial=forward(seed);stack=[('search',tuple(range(len(encoded))),dict(seed))] if initial is True else []
    while stack and not censored:
        task=stack.pop();kind=task[0]
        if kind in ['search','parse']:
            if nodes>=max_nodes:censored=True;break
            nodes+=1
        if kind=='search':
            _,remaining,key=task
            if not remaining:
                signature=tuple(sorted(key.items()))
                if signature not in seen:
                    seen.add(signature);solutions.append([list(v) for v in signature])
                    if len(solutions)>=max_solutions:censored=True;break
                continue
            keyset=set(key)
            index=min(remaining,key=lambda i:(len(unitsets[i]-keyset),-sum(u in key for u in encoded[i]),-repeats[i],i));row=encoded[index];rest=tuple(i for i in remaining if i!=index)
            if unitsets[index]<=keyset:
                if checks>=max_word_checks:censored=True;break
                checks+=1
                if ''.join(key[u] for u in row) in wordset:stack.append(('search',rest,key))
            else:
                lo=sum(len(key[u]) if u in key else 1 for u in row);hi=sum(len(key[u]) if u in key else max_expansion for u in row);eligible=[word for word in words if lo<=len(word)<=hi];stack.append(('word_loop',row,rest,key,eligible,0))
        elif kind=='word_loop':
            _,row,rest,key,eligible,index=task
            if index==len(eligible):continue
            if checks>=max_word_checks:censored=True;break
            checks+=1;stack.append(('word_loop',row,rest,key,eligible,index+1));stack.append(('parse',row,eligible[index],0,0,rest,key))
        elif kind=='parse':
            _,row,text,pos,offset,rest,key=task
            if pos==len(row):
                if offset==len(text):stack.append(('search',rest,key))
                continue
            u=row[pos]
            if u in key:
                value=key[u]
                if text.startswith(value,offset):stack.append(('parse',row,text,pos+1,offset+len(value),rest,key))
                continue
            lo=sum(len(key[v]) if v in key else 1 for v in row[pos+1:]);ceiling=min(max_expansion,len(text)-offset-lo);used=set(key.values())
            # A continuation preserves ascending-length DFS, including gate caps.
            stack.append(('expand',row,text,pos,offset,rest,key,u,1,ceiling,used))
        if kind=='expand':
            _,row,text,pos,offset,rest,key,u,n,ceiling,used=task
            if n>ceiling:continue
            stack.append(('expand',row,text,pos,offset,rest,key,u,n+1,ceiling,used));value=text[offset:offset+n]
            if value in used:continue
            new=dict(key);new[u]=value;possible=forward(new,u)
            if possible is True:stack.append(('parse',row,text,pos+1,offset+n,rest,new))
            elif possible is False:pruned+=1
    return dict(status='CENSORED' if censored else 'COMPLETE',solutions=solutions,solutions_found=len(solutions),model_unique_key=not censored and len(solutions)==1,nodes=nodes,word_checks=checks,gate_calls=calls,gate_cache_hits=hits,gate_negative_misses=negatives,forward_pruned_branches=pruned,forward_unique_constraints=len(constraints),main_word_occurrences=len(encoded),initial_relaxation_possible=initial,vocabulary_distinct=len(words),historical_truth_not_certified=True,forward_positives_not_global_completions=True)
