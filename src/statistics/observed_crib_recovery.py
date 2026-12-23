"""Observed-unit crib restrictions and partial readings, never arbitrary fills."""
import math
from src.statistics.unit_expansion_crib import solve_cribs

def recover_observed(encoded,plaintext,units,alphabet,L,max_nodes=250000,max_solutions=256):
    if not units or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Distinct unit inventory')
    if not alphabet or len(set(alphabet))!=len(alphabet) or any(not isinstance(ch,str) or len(ch)!=1 for ch in alphabet):raise ValueError('Literal public alphabet')
    if L not in (1,2,4) or type(L) is not int or len(encoded)!=len(plaintext):raise ValueError('Aligned words and bound')
    if any(not w or not set(w)<=set(units) for w in encoded) or any(not isinstance(w,str) or not w or not set(w)<=set(alphabet) for w in plaintext):raise ValueError('Input outside registered word/alphabet scope')
    D=sum(len(alphabet)**j for j in range(1,L+1));M=len(units);observed=sorted({u for w in encoded for u in w})
    if D<M:r=dict(status='COMPLETE',nodes=0,solutions=[],solutions_found=0,model_unique_key=False,historical_truth_not_certified=True)
    elif not encoded:r=dict(status='COMPLETE',nodes=0,solutions=[[]],solutions_found=1,model_unique_key=True,historical_truth_not_certified=True)
    else:r=solve_cribs(encoded,plaintext,max_expansion=L,max_nodes=max_nodes,max_solutions=max_solutions)
    maps=r['solutions'];b=len(observed);per=math.perm(D-b,M-b) if D>=M else 0
    common=None
    if r['status']=='COMPLETE' and maps:
        dictionaries=[dict(m) for m in maps];common=[[u,dictionaries[0][u]] for u in observed if all(d[u]==dictionaries[0][u] for d in dictionaries)]
    return dict(status=r['status'],nodes=r['nodes'],solutions=maps,solutions_found=len(maps),observed_units=observed,unobserved_units=[u for u in units if u not in observed],domain_codewords=D,original_inventory_size=M,global_capacity_excluded=D<M,full_completions_per_observed_restriction=per,complete_full_key_count=None if r['status']!='COMPLETE' else len(maps)*per,common_observed_bindings=common,first_map=maps[0] if maps else None,no_unused_unit_assignments_or_UD_assumed=True)

def read_with_partial(units,bindings,teacher_defined=True):
    if not teacher_defined:return dict(status='TEACHER_UNDEFINED',prediction=None,missing_units=None)
    if bindings is None:return dict(status='MAP_UNAVAILABLE',prediction=None,missing_units=None)
    key=dict(bindings);missing=sorted(set(units)-set(key))
    return dict(status='ABSTAIN_UNASSIGNED' if missing else 'PREDICTED',prediction=None if missing else ''.join(key[u] for u in units),missing_units=missing)

def canonical_pattern(word):
    positions={};pattern=[]
    for ch in word:
        if ch not in positions:positions[ch]=len(positions)
        pattern.append(positions[ch])
    return tuple(pattern)

