"""Literal agreement-extension certificates, not a word/key decoder."""
import itertools,math

def agreement_extension(units,alphabet,partial,teacher,requested_units,max_codeword_length=2):
    L=max_codeword_length
    if type(L) is not int or L not in (1,2) or not isinstance(units,(list,tuple)) or not 1<=len(units)<=64 or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Qualified unit inventory/L1-L2')
    if not isinstance(alphabet,(list,tuple)) or not 1<=len(alphabet)<=4096 or len(set(alphabet))!=len(alphabet) or any(type(a) is not str or len(a)!=1 or 0xd800<=ord(a)<=0xdfff for a in alphabet):raise ValueError('Literal distinct scalar alphabet')
    aset=set(alphabet);uset=set(units)
    def parse(rows,full=False):
        if not isinstance(rows,(list,tuple)) or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or p[0] not in uset or type(p[1]) is not str or not 1<=len(p[1])<=L or not set(p[1])<=aset for p in rows):raise ValueError('Literal bounded key rows')
        key=dict(rows)
        if len(key)!=len(rows) or len(set(key.values()))!=len(key) or (full and set(key)!=uset):raise ValueError('Injective partial/complete teacher required')
        return key
    p=parse(partial);t=parse(teacher,True)
    if not isinstance(requested_units,(list,tuple)) or len(set(requested_units))!=len(requested_units) or any(type(u) is not int or u not in uset for u in requested_units):raise ValueError('Distinct original requested units')
    owners={v:u for u,v in p.items()};D=sum(len(alphabet)**ell for ell in range(1,L+1));reason=witness=None
    for u in requested_units:
        if u in p and p[u]!=t[u]:reason='UNIT_DISAGREEMENT';witness=dict(unit=u,partial_code=p[u],teacher_code=t[u]);break
        if t[u] in owners and owners[t[u]]!=u:reason='CODEWORD_OWNERSHIP_CONFLICT';witness=dict(requested_unit=u,partial_owner=owners[t[u]],code=t[u]);break
    if reason:return dict(status='AGREEMENT_EXTENSION_CONFLICT',reason=reason,conflict=witness,full_key=None,completion_count=0,no_ordinary_parent_or_language_exclusion=True,oracle_not_recovery=True)
    merged=dict(p);merged.update((u,t[u]) for u in requested_units);used=set(merged.values());count=math.perm(D-len(merged),len(units)-len(merged));assert count>0
    codes=(''.join(v) for ell in range(1,L+1) for v in itertools.product(alphabet,repeat=ell))
    for u in units:
        if u not in merged:
            code=next(v for v in codes if v not in used);merged[u]=code;used.add(code)
    return dict(status='AGREEMENT_EXTENSION_EXISTS',reason=None,conflict=None,full_key=[[u,merged[u]] for u in units],completion_count=count,no_ordinary_parent_or_language_exclusion=True,oracle_not_recovery=True)
