"""Qualified K<=1 length-two subfamilies; negatives never reject broad parents.

Original alphabets are mandatory. A>=M permits explicit singleton padding of
wildcard units. Unrestricted parent cylinder counts are kept as parent counts.
"""
import math,time
from src.statistics.finite_support_table_refutation_decision import decide_tables

def decide_sparse_tables(unit_inventory,atom_alphabet,groups,base_bindings=(),
                         max_codeword_length=2,max_expanded_units=1,
                         max_nodes=100000,max_states=100000,max_seconds=15):
    start=time.monotonic();units=unit_inventory;alphabet=atom_alphabet;L=max_codeword_length;K=max_expanded_units
    if not isinstance(units,(list,tuple)) or not 1<=len(units)<=64 or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Distinct bounded units required')
    if not isinstance(alphabet,(list,tuple)) or not 1<=len(alphabet)<=4096 or len(set(alphabet))!=len(alphabet) or any(type(a) is not str or len(a)!=1 or 0xd800<=ord(a)<=0xdfff for a in alphabet):raise ValueError('Distinct scalar atoms required')
    if type(K) is not int or K not in (0,1) or type(L) is not int or L not in (1,2):raise ValueError('Only qualified K0/K1 and L1/L2 scope')
    if type(max_nodes) is not int or not 1<=max_nodes<=1000000 or type(max_states) is not int or not 1<=max_states<=1000000 or type(max_seconds) not in (int,float) or not math.isfinite(max_seconds) or not 0<max_seconds<=600:raise ValueError('Qualified positive budgets required')
    if not isinstance(groups,(list,tuple)) or len(groups)>128 or any(not isinstance(g,(list,tuple)) or len(g)>100000 for g in groups) or sum(map(len,groups))>1000000:raise ValueError('Bounded complete factor groups required')
    aset=set(alphabet);uset=set(units);D=sum(len(alphabet)**n for n in range(1,L+1))
    def validate(row):
        if not isinstance(row,(list,tuple)) or len(row)>64 or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or p[0] not in uset or type(p[1]) is not str or not 1<=len(p[1])<=L or not set(p[1])<=aset for p in row):raise ValueError('Literal bounded rows required')
        k=dict(row)
        if len(k)!=len(row) or len(k)!=len(set(k.values())):raise ValueError('Injective partial rows required')
        return k
    base=validate(base_bindings);indices=[]
    for group in groups:
        buckets={None:[]}
        for i,row in enumerate(group):
            k=validate(row);double=[u for u,v in k.items() if len(v)==2]
            if len(double)<=1:buckets.setdefault(double[0] if double else None,[]).append(i)
        indices.append(buckets)
    branches=[];nodes=states=0
    def finish(status,witness=None,full=None,reason=None,negative=None):
        return dict(status=status,witness=witness,full_sparse_key=full,stop_reason=reason,
          negative_certificate=negative,branches=branches,nodes=nodes,states=states,
          original_domain=D,max_expanded_units=K,original_alphabet_size=len(alphabet),
          parent_status='POSSIBLE' if status=='POSSIBLE' else 'NOT_INFERRED',
          no_child_negative_to_parent_transfer=True,no_restricted_count_or_UD_claim=True,
          seconds=time.monotonic()-start)
    if len(alphabet)<len(units):return finish('UNSUPPORTED',reason='ORIGINAL_A_BELOW_M_SINGLETON_PADDING_UNQUALIFIED')
    choices=[None] if K==0 or L==1 else list(units);base_double={u for u,v in base.items() if len(v)==2};had_unknown=False
    for expanded in choices:
        remaining=max_seconds-(time.monotonic()-start)
        if remaining<=0:return finish('UNKNOWN_CENSORED',reason='TOTAL_TIME_CAP')
        if not base_double<=(set() if expanded is None else {expanded}):
            branches.append(dict(expanded_unit=expanded,status='IMPOSSIBLE',reason='BASE_EXPANSION_BUDGET'));continue
        original_rows=[sorted(b.get(None,[])+(b.get(expanded,[]) if expanded is not None else [])) for b in indices]
        empty=next((i for i,r in enumerate(original_rows) if not r),None)
        if empty is not None:
            branches.append(dict(expanded_unit=expanded,status='IMPOSSIBLE',reason='EMPTY_COMPLETE_FILTERED_FACTOR',empty_factor_index=empty));continue
        if nodes>=max_nodes or states>=max_states:return finish('UNKNOWN_CENSORED',reason='TOTAL_NODE_OR_STATE_CAP')
        filtered=[[group[i] for i in keep] for group,keep in zip(groups,original_rows)]
        remaining=max_seconds-(time.monotonic()-start)
        if remaining<=0:return finish('UNKNOWN_CENSORED',reason='TOTAL_TIME_CAP')
        r=decide_tables(units,alphabet,filtered,base_bindings,L,max_nodes-nodes,max_states-states,remaining)
        nodes+=r['nodes'];states+=r['states'];branches.append(dict(expanded_unit=expanded,status=r['status'],solver_result=r))
        if r['status']=='UNKNOWN_CENSORED':had_unknown=True;continue
        if r['status']=='POSSIBLE':
            w=dict(r['witness']);w['chosen_input_row_indices']=[keep[i] for keep,i in zip(original_rows,w['chosen_input_row_indices'])]
            key=dict(w['bindings']);assert sum(len(v)==2 for v in key.values())<=K
            unused=[u for u in units if u not in key];free=[a for a in alphabet if a not in set(key.values())];assert len(free)>=len(unused)
            key.update(zip(unused,free));assert len(key)==len(set(key.values()))==len(units)
            return finish('POSSIBLE',w,[[u,key[u]] for u in units])
    return finish('UNKNOWN_CENSORED',reason='BRANCH_CENSORED') if had_unknown else finish('IMPOSSIBLE',negative='ALL_SPARSE_EXPANSION_BRANCHES_COMPLETELY_REJECTED')
