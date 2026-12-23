"""Recursive implementation with in-place keys versus copied-key continuations.

The previously qualified relaxation predicate is shared and explicitly disclosed.
"""
from collections import OrderedDict
from src.statistics.partial_dictionary_relaxation import DictionaryRelaxation
def replay_seeded(encoded,vocabulary,max_expansion,max_nodes,max_word_checks,max_solutions,max_gate_calls,gate_cache_entries,initial_key=None):
    words=sorted(set(vocabulary));wordset=set(words);unitsets=[set(row) for row in encoded];repeats=[len(row)-len(s) for row,s in zip(encoded,unitsets)]
    constraints=[];seenconstraints=set()
    for row in encoded:
        t=tuple(row)
        if t not in seenconstraints:seenconstraints.add(t);constraints.append(t)
    relevantunits=[sorted(set(row)) for row in constraints];incidence={}
    for i,row in enumerate(relevantunits):
        for u in row:incidence.setdefault(u,[]).append(i)
    predicate=DictionaryRelaxation(words,max_expansion,gate_cache_entries);memo=OrderedDict();calls=0;hits=0;negative=0;pruned=0;nodes=0;checks=0;solutions=[];seen=set();censored=False;key=dict(initial_key or {});used=set(key.values())
    def check_forward(changed=None):
        nonlocal calls,hits,negative,censored
        for ci in (range(len(constraints)) if changed is None else incidence[changed]):
            values=tuple((u,key[u]) for u in relevantunits[ci] if u in key);signature=(ci,values)
            if signature in memo:hits+=1;possible=memo[signature];memo.move_to_end(signature)
            else:
                if calls>=max_gate_calls:censored=True;return None
                calls+=1;possible=predicate.check(constraints[ci],dict(values))['classification']=='POSSIBLE_RELAXED'
                negative+=int(not possible)
                if gate_cache_entries:
                    memo[signature]=possible
                    if len(memo)>gate_cache_entries:memo.popitem(last=False)
            if not possible:return False
        return True
    def enter():
        nonlocal nodes,censored
        if censored:return False
        if nodes>=max_nodes:censored=True;return False
        nodes+=1;return True
    def word_check():
        nonlocal checks,censored
        if checks>=max_word_checks:censored=True;return False
        checks+=1;return True
    def search(remaining):
        nonlocal censored
        if not enter():return
        if not remaining:
            signature=tuple(sorted(key.items()))
            if signature not in seen:
                seen.add(signature);solutions.append([list(v) for v in signature])
                if len(solutions)>=max_solutions:censored=True
            return
        bound=set(key);ranks=[]
        for i in remaining:ranks.append(((len(unitsets[i]-bound),-sum(u in key for u in encoded[i]),-repeats[i],i),i))
        index=min(ranks)[1];row=encoded[index];rest=tuple(i for i in remaining if i!=index)
        if unitsets[index]<=bound:
            if word_check() and ''.join(key[u] for u in row) in wordset:search(rest)
            return
        lo=sum(len(key[u]) if u in key else 1 for u in row);hi=sum(len(key[u]) if u in key else max_expansion for u in row)
        for text in words:
            if not lo<=len(text)<=hi:continue
            if not word_check():return
            parse(row,text,0,0,rest)
            if censored:return
    def parse(row,text,pos,offset,rest):
        nonlocal pruned
        if not enter():return
        if pos==len(row):
            if offset==len(text):search(rest)
            return
        u=row[pos]
        if u in key:
            value=key[u]
            if text.startswith(value,offset):parse(row,text,pos+1,offset+len(value),rest)
            return
        minimum=sum(len(key[v]) if v in key else 1 for v in row[pos+1:]);ceiling=min(max_expansion,len(text)-offset-minimum)
        for n in range(1,ceiling+1):
            value=text[offset:offset+n]
            if value in used:continue
            key[u]=value;used.add(value);possible=check_forward(u)
            if possible is True:parse(row,text,pos+1,offset+n,rest)
            elif possible is False:pruned+=1
            used.remove(value);del key[u]
            if censored:return
    initial=check_forward()
    if initial is True:search(tuple(range(len(encoded))))
    return dict(status='CENSORED' if censored else 'COMPLETE',solutions=solutions,solutions_found=len(solutions),model_unique_key=not censored and len(solutions)==1,nodes=nodes,word_checks=checks,gate_calls=calls,gate_cache_hits=hits,gate_negative_misses=negative,forward_pruned_branches=pruned,forward_unique_constraints=len(constraints),main_word_occurrences=len(encoded),initial_relaxation_possible=initial,vocabulary_distinct=len(words),historical_truth_not_certified=True,forward_positives_not_global_completions=True)
