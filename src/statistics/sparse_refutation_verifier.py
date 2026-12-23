"""Check all sparse branches literally; no decision-engine/adapter imports."""
import math,time
from src.statistics.finite_support_refutation_verifier import verify_refutation

def verify_sparse_negative(unit_inventory,atom_alphabet,groups,result,
                           base_bindings=(),max_codeword_length=2,
                           max_expanded_units=1,max_seconds=60):
    start=time.monotonic();units=unit_inventory;alphabet=atom_alphabet;L=max_codeword_length;K=max_expanded_units;counts=dict(DAG_proofs=0,empty_factor_certificates=0,base_budget_certificates=0,refutation_nodes=0);checked=0
    def finish(status,reason=None):return dict(status=status,reason=reason,verified_branches=checked,seconds=time.monotonic()-start,no_parent_negative_transfer=True,**counts)
    if type(K) is not int or K not in [0,1] or type(L) is not int or L not in [1,2] or not math.isfinite(max_seconds) or not 0<max_seconds<=600:raise ValueError('Qualified K/L/budget required')
    if not isinstance(units,(list,tuple)) or not 1<=len(units)<=64 or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Qualified units required')
    if not isinstance(alphabet,(list,tuple)) or not 1<=len(alphabet)<=4096 or len(set(alphabet))!=len(alphabet) or any(type(a) is not str or len(a)!=1 or 0xd800<=ord(a)<=0xdfff for a in alphabet):raise ValueError('Literal original alphabet required')
    if len(alphabet)<len(units):return finish('INVALID','A_BELOW_M_OUTSIDE_QUALIFIED_SCOPE')
    if not isinstance(groups,(list,tuple)) or len(groups)>128 or any(not isinstance(g,(list,tuple)) or len(g)>100000 for g in groups) or sum(map(len,groups))>1000000:raise ValueError('Bounded complete groups required')
    uset=set(units);aset=set(alphabet)
    def key(row):
        if not isinstance(row,(list,tuple)) or len(row)>64 or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or p[0] not in uset or type(p[1]) is not str or not 1<=len(p[1])<=L or not set(p[1])<=aset for p in row):raise ValueError('Literal bounded binding required')
        k=dict(row)
        if len(k)!=len(row) or len(k)!=len(set(k.values())):raise ValueError('Injective partial key required')
        return k
    base=key(base_bindings);double_base={u for u,v in base.items() if len(v)==2};row_twos=[]
    for group in groups:row_twos.append([{u for u,v in key(row).items() if len(v)==2} for row in group])
    if not isinstance(result,dict) or result.get('status')!='IMPOSSIBLE' or result.get('max_expanded_units')!=K or result.get('original_domain')!=sum(len(alphabet)**n for n in range(1,L+1)):return finish('INVALID','NOT_A_MATCHING_COMPLETED_CHILD_NEGATIVE')
    choices=[None] if K==0 or L==1 else list(units);branches=result.get('branches')
    if not isinstance(branches,list) or len(branches)!=len(choices) or any(not isinstance(b,dict) for b in branches) or [b.get('expanded_unit') for b in branches]!=choices:return finish('INVALID','MISSING_DUPLICATE_OR_CHANGED_EXPANSION_BRANCH')
    for special,branch in zip(choices,branches):
        if time.monotonic()-start>=max_seconds:return finish('UNKNOWN_CENSORED','VERIFICATION_TIME_CAP')
        allowed=set() if special is None else {special}
        if branch.get('status')!='IMPOSSIBLE':return finish('INVALID','UNFINISHED_BRANCH')
        if not double_base<=allowed:
            if branch.get('reason')!='BASE_EXPANSION_BUDGET':return finish('INVALID','BASE_CERTIFICATE_TYPE')
            counts['base_budget_certificates']+=1
        else:
            filtered=[[row for row,twos in zip(group,rt) if twos<=allowed] for group,rt in zip(groups,row_twos)]
            if branch.get('reason')=='EMPTY_COMPLETE_FILTERED_FACTOR':
                i=branch.get('empty_factor_index')
                if type(i) is not int or not 0<=i<len(filtered) or filtered[i]:return finish('INVALID','FALSE_EMPTY_FACTOR')
                counts['empty_factor_certificates']+=1
            else:
                solver=branch.get('solver_result');remaining=max_seconds-(time.monotonic()-start)
                if remaining<=0:return finish('UNKNOWN_CENSORED','VERIFICATION_TIME_CAP')
                if not isinstance(solver,dict) or solver.get('status')!='IMPOSSIBLE':return finish('INVALID','MISSING_COMPLETED_BRANCH_REFUTATION')
                v=verify_refutation(units,alphabet,filtered,solver.get('refutation'),base_bindings,L,remaining)
                if v['status']!='VERIFIED':return finish(v['status'],'BRANCH_REFUTATION_'+str(v.get('reason')))
                counts['DAG_proofs']+=1;counts['refutation_nodes']+=v['checked_nodes']
        checked+=1
    return finish('VERIFIED')
