"""Bounded exact unit relabelings preserving a supplied literal word-type set."""
import itertools,math

def automorphisms(words,units,max_permutations=100000):
    if not isinstance(units,(list,tuple)) or not units or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Distinct nonnegative inventory required')
    if any(not w or any(u not in units for u in w) for w in words):raise ValueError('Literal inventory words required')
    if type(max_permutations) is not int or max_permutations<1:raise ValueError('Positive enumeration cap required')
    vocabulary=set(map(tuple,words));maps=[];checked=0;required=math.factorial(len(units))
    for sequence in itertools.permutations(units):
        if checked>=max_permutations:break
        checked+=1;p=dict(zip(units,sequence))
        if {tuple(p[u] for u in w) for w in vocabulary}==vocabulary:maps.append([[u,p[u]] for u in units])
    return dict(status='COMPLETE' if checked==required else 'CENSORED',permutations_checked=checked,total_permutations=required,automorphisms=maps,returned_maps_sound=True,not_a_full_codekey_set=True)

def transform_key(key,permutation):
    key=dict(key);p=dict(permutation)
    if set(key)!=set(p) or set(p.values())!=set(p) or len(set(key.values()))!=len(key):raise ValueError('Complete injective key and unit permutation required')
    return [[u,key[p[u]]] for u in sorted(key)]
