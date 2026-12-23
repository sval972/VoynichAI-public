# E640 derivative: qualified E627 predicate/traversal plus checkable refutations.
# Original source remains immutable; exact edit receipt retained.
"""Exact common injective key for unions of finite partial-key cylinders.

Bit masks propagate conflicts of unit values and codeword ownership. Original
unused code capacity is preserved, not replaced by the observed value pool.
"""
import math,time,json,hashlib

def _predicate_digest(units,alphabet,groups,base,L):
    payload=dict(unit_inventory=list(units),atom_alphabet=list(alphabet))
    payload['groups']=[[[[u,v] for u,v in row] for row in group] for group in groups]
    payload.update(base_bindings=[[u,v] for u,v in base],max_codeword_length=L)
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')).hexdigest()


def _fully_bound_rows(compatible,unit_any,assigned,upos):
    missing=0
    for u,rows in unit_any.items():
        if not assigned&(1<<upos[u]):missing|=rows
    return compatible&~missing

class _Censor(Exception):pass

def decide_tables(unit_inventory,atom_alphabet,groups,base_bindings=(),
                  max_codeword_length=2,max_nodes=100000,max_states=100000,max_seconds=30):
    start=time.monotonic();units=unit_inventory;alphabet=atom_alphabet;L=max_codeword_length
    proof_nodes=[];proof_by_signature={};proof_bytes=0;refutation=None;digest=None
    if not isinstance(units,(list,tuple)) or not 1<=len(units)<=64 or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Distinct bounded units required')
    if not isinstance(alphabet,(list,tuple)) or not 1<=len(alphabet)<=4096 or len(set(alphabet))!=len(alphabet) or any(type(a) is not str or len(a)!=1 or 0xd800<=ord(a)<=0xdfff for a in alphabet):raise ValueError('Distinct scalar atoms required')
    if type(L) is not int or not 1<=L<=8 or type(max_nodes) is not int or not 1<=max_nodes<=1000000 or type(max_states) is not int or not 1<=max_states<=1000000 or type(max_seconds) not in [int,float] or not math.isfinite(max_seconds) or not 0<max_seconds<=600:raise ValueError('Qualified positive bounds required')
    D=sum(len(alphabet)**n for n in range(1,L+1))
    if D>2**31:raise ValueError('Qualified original domain exceeded')
    if not isinstance(groups,(list,tuple)) or len(groups)>128 or any(not isinstance(g,(list,tuple)) or len(g)>100000 for g in groups) or sum(map(len,groups))>1000000:raise ValueError('Bounded finite row groups required')
    aset=set(alphabet);uset=set(units);nodes=0;seen=set();reason=None;factors=[];unit_any=[];value_any=[];unit_value=[];row_units=[];original_indices=[];value_set=set();base=None
    def validate(row):
        if not isinstance(row,(list,tuple)) or len(row)>64 or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or p[0] not in uset or type(p[1]) is not str or not 1<=len(p[1])<=L or not set(p[1])<=aset for p in row):raise ValueError('Literal bounded partial binding rows required')
        k=dict(row)
        if len(k)!=len(row) or len(k)!=len(set(k.values())):raise ValueError('Each row must be an injective partial key')
        return tuple(sorted(k.items()))
    base=dict(validate(base_bindings));value_set.update(base.values());upos={u:i for i,u in enumerate(units)}
    def check_time():
        nonlocal reason
        if time.monotonic()-start>=max_seconds:reason='TIME_CAP';raise _Censor()
    def finish(status,w=None,certificate=None):return dict(status=status,witness=w,negative_certificate=certificate,stop_reason=reason,nodes=nodes,states=len(seen),original_domain=D,seconds=time.monotonic()-start,no_global_UD_or_reading_probability_claim=True,original_unused_capacity_preserved=True,refutation=refutation,proof_nodes_created=len(proof_nodes),proof_bytes=proof_bytes)
    try:
        for g in groups:
            unique={}
            for i,row in enumerate(g):
                check_time();r=validate(row);unique.setdefault(r,i);value_set.update(v for u,v in r)
            ordered=sorted(unique,key=lambda r:(len(r),r));factors.append(ordered);original_indices.append([unique[r] for r in ordered])
        digest=_predicate_digest(units,alphabet,groups,base_bindings,L)
        if D<len(units):
            refutation=dict(format='FINITE_SUPPORT_REFUTATION_V1',kind='CAPACITY',predicate_sha256=digest,original_domain=D,unit_count=len(units))
            return finish('IMPOSSIBLE',certificate='ORIGINAL_COMMON_DOMAIN_CAPACITY')
        values=sorted(value_set,key=lambda v:(len(v),v));vid={v:i for i,v in enumerate(values)};coded=[]
        for rows in factors:
            ua={};va={};uv={};ru=[];rr=[]
            for i,row in enumerate(rows):
                check_time();flag=1<<i;mask=0;encoded=[]
                for u,v in row:
                    vi=vid[v];ua[u]=ua.get(u,0)|flag;va[vi]=va.get(vi,0)|flag;uv[u,vi]=uv.get((u,vi),0)|flag;mask|=1<<upos[u];encoded.append((u,vi))
                ru.append(mask);rr.append(tuple(encoded))
            unit_any.append(ua);value_any.append(va);unit_value.append(uv);row_units.append(ru);coded.append(rr)
        def prove(signature,factor,children):
            nonlocal proof_bytes,reason
            node=dict(bindings=[[u,values[v]] for u,v in signature],factor_index=factor,children=children)
            size=len(json.dumps(node,ensure_ascii=False,separators=(',',':')).encode('utf8'))
            if len(proof_nodes)>=100000 or proof_bytes+size>67108864:
                reason='PROOF_STORAGE_CAP';raise _Censor()
            proof_by_signature[signature]=len(proof_nodes);proof_nodes.append(node);proof_bytes+=size
        def restrict(masks,assignments):
            out=list(masks)
            for u,v in assignments:
                for g in range(len(out)):
                    equal=unit_value[g].get((u,v),0);conflict=(unit_any[g].get(u,0)|value_any[g].get(v,0))&~equal;out[g]&=~conflict
            return tuple(out)
        initial={u:vid[v] for u,v in base.items()};masks=restrict(tuple((1<<len(rows))-1 for rows in coded),initial.items())
        def visit(key,masks,assigned):
            nonlocal nodes,reason
            check_time();nodes+=1
            if nodes>max_nodes:reason='NODE_CAP';raise _Censor()
            signature=tuple(sorted(key.items()))
            if signature in seen:
                assert signature in proof_by_signature
                return None
            if len(seen)>=max_states:reason='STATE_CAP';raise _Censor()
            seen.add(signature);selected=None;best=None;witness_rows=[]
            for g,m in enumerate(masks):
                if not m:
                    prove(signature,g,[])
                    return None
                complete=_fully_bound_rows(m,unit_any[g],assigned,upos)
                satisfied=(complete&-complete).bit_length()-1 if complete else None
                witness_rows.append(satisfied)
                if satisfied is None and (best is None or m.bit_count()<best):selected=g;best=m.bit_count()
            if selected is None:
                needed=set(base)
                for g,i in enumerate(witness_rows):needed.update(u for u,v in coded[g][i])
                projected={u:values[key[u]] for u in sorted(needed)};unused=[u for u in units if u not in projected]
                return dict(bindings=[[u,projected[u]] for u in sorted(projected)],unassigned_units=unused,full_completion_count=math.perm(D-len(projected),len(unused)),chosen_input_row_indices=[original_indices[g][i] for g,i in enumerate(witness_rows)],one_partial_existence_witness_not_full_key_enumeration=True)
            bits=masks[selected];children=[]
            while bits:
                flag=bits&-bits;i=flag.bit_length()-1;bits-=flag;extra=[(u,v) for u,v in coded[selected][i] if u not in key];assert extra
                new=dict(key);new.update(extra);assert len(new)==len(set(new.values()));mask=assigned
                for u,v in extra:mask|=1<<upos[u]
                w=visit(new,restrict(masks,extra),mask)
                if w is not None:return w
                child=proof_by_signature[tuple(sorted(new.items()))]
                children.append([original_indices[selected][i],child])
            prove(signature,selected,children)
            return None
        assigned=sum(1<<upos[u] for u in initial);w=visit(initial,masks,assigned)
        if w is None:
            refutation=dict(format='FINITE_SUPPORT_REFUTATION_V1',kind='DAG',predicate_sha256=digest,root_id=proof_by_signature[tuple(sorted(initial.items()))],nodes=proof_nodes)
        return finish('POSSIBLE',w) if w is not None else finish('IMPOSSIBLE',certificate='COMPLETE_FINITE_SUPPORT_TABLE_SEARCH')
    except _Censor:return finish('UNKNOWN_CENSORED')
