"""Finite partial-key factors as Boolean choices and cardinality constraints.

No literal assignment is required for a unit unused by chosen support rows.
Original D>=M guarantees an unrestricted injective completion of that partial
key. This is existence only, not full-key counting or a global UD model.
"""
import math,time
from src.statistics.dictionary_dag_code_decision import _local_z3

class _CompileCap(Exception):pass

def decide_boolean_tables(unit_inventory,atom_alphabet,groups,base_bindings=(),max_codeword_length=2,
                          timeout_ms=5000,resource_limit=5000000,max_compile_seconds=30,
                          max_rows=1000000,max_terms=5000000,max_variables=100000):
    start=time.monotonic();units=unit_inventory;alphabet=atom_alphabet;L=max_codeword_length
    if not isinstance(units,(list,tuple)) or not 1<=len(units)<=64 or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Distinct bounded nonnegative units required')
    if not isinstance(alphabet,(list,tuple)) or not 1<=len(alphabet)<=4096 or len(set(alphabet))!=len(alphabet) or any(type(c) is not str or len(c)!=1 or 0xd800<=ord(c)<=0xdfff for c in alphabet):raise ValueError('Distinct literal scalar atoms required')
    if type(L) is not int or L not in [1,2]:raise ValueError('Qualified L1/L2 only')
    D=sum(len(alphabet)**n for n in range(1,L+1))
    if D>2**31:raise ValueError('Original code domain exceeded')
    if type(timeout_ms) is not int or not 1<=timeout_ms<=60000 or type(resource_limit) is not int or not 1<=resource_limit<=1000000000 or type(max_compile_seconds) not in [int,float] or not math.isfinite(max_compile_seconds) or not 0<max_compile_seconds<=600:raise ValueError('Bounded solver controls required')
    for n,cap in [(max_rows,1000000),(max_terms,5000000),(max_variables,100000)]:
        if type(n) is not int or not 1<=n<=cap:raise ValueError('Bounded formula size required')
    if not isinstance(groups,(list,tuple)) or len(groups)>128 or any(not isinstance(g,(list,tuple)) or len(g)>100000 for g in groups) or sum(map(len,groups))>1000000:raise ValueError('Bounded finite factors required')
    aset=set(alphabet);uset=set(units)
    def row(r):
        if not isinstance(r,(list,tuple)) or len(r)>64 or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or p[0] not in uset or type(p[1]) is not str or not 1<=len(p[1])<=L or not set(p[1])<=aset for p in r):raise ValueError('Literal injective partial rows required')
        k=dict(r)
        if len(k)!=len(r) or len(set(k.values()))!=len(k):raise ValueError('Row must be an injective partial key')
        return tuple(sorted(k.items()))
    base=row(base_bindings);normalized=[[row(r) for r in g] for g in groups];nr=sum(map(len,normalized));nt=sum(len(r) for g in normalized for r in g);variables=set(base)|{p for g in normalized for r in g for p in r};nv=len(variables);check_seconds=0;formula_bytes=0;negative_core=None
    def finish(status,w=None,reason=None,complete=False):
        return dict(status=status,witness=w,reason=reason,negative_certificate=reason if status=='IMPOSSIBLE' else None,stop_reason=reason if status in ['UNKNOWN_CENSORED','UNSUPPORTED_SCOPE'] else None,compilation_complete=complete,original_domain=D,rows=nr,terms=nt,variables=nv,formula_bytes=formula_bytes,negative_core_group_indices=negative_core,constructor="NUMERIC_SMT2_NATIVE_PARSE_TRACKED_FACTORS",compile_seconds=time.monotonic()-start-check_seconds,check_seconds=check_seconds,seconds=time.monotonic()-start,no_global_UD_or_language_claim=True,unrestricted_count_not_UD_count=True)
    if D<len(units):return finish('IMPOSSIBLE',reason='ORIGINAL_COMMON_DOMAIN_CAPACITY',complete=True)
    if nr>max_rows or nt>max_terms or nv>max_variables:return finish('UNSUPPORTED_SCOPE',reason='FROZEN_FORMULA_SIZE_CAP')
    def tick():
        if time.monotonic()-start>=max_compile_seconds:raise _CompileCap()
    try:
        tick();z3=_local_z3();pairs=sorted(variables);names={p:'support_choice_'+str(i) for i,p in enumerate(pairs)};literals={p:z3.Bool(name) for p,name in names.items()};group_names=['factor_active_'+str(i) for i in range(len(normalized))];assumptions=[z3.Bool(name) for name in group_names];decls={name:literals[p] for p,name in names.items()};decls.update(zip(group_names,assumptions));byunit={};byvalue={};lines=[]
        for u,v in pairs:byunit.setdefault(u,[]).append(names[u,v]);byvalue.setdefault(v,[]).append(names[u,v])
        for family in [byunit,byvalue]:
            for ls in family.values():
                tick()
                if len(ls)>1:lines.append('(assert ((_ at-most 1) '+' '.join(ls)+'))')
        for p in base:lines.append('(assert '+names[p]+')')
        cache={};assembled=0
        for gi,group in enumerate(normalized):
            terms=[]
            for r in group:
                assembled+=1
                if assembled%128==0:tick()
                if r not in cache:
                    values=[names[p] for p in r];cache[r]='true' if not values else values[0] if len(values)==1 else '(and '+' '.join(values)+')'
                terms.append(cache[r])
            expression='false' if not terms else terms[0] if len(terms)==1 else '(or '+' '.join(terms)+')';lines.append('(assert (=> '+group_names[gi]+' '+expression+'))');tick()
        text='\n'.join(lines);assert text.isascii();formula_bytes=len(text)
        if formula_bytes>268435456:return finish('UNSUPPORTED_SCOPE',reason='FORMULA_TEXT_BYTE_CAP')
        tick();solver=z3.SolverFor('QF_FD');solver.set(timeout=timeout_ms,rlimit=resource_limit,random_seed=0);solver.add(z3.parse_smt2_string(text,decls=decls));tick()
    except _CompileCap:return finish('UNKNOWN_CENSORED',reason='COMPILATION_TIME_CAP')
    ts=time.monotonic();answer=solver.check(*assumptions);check_seconds=time.monotonic()-ts
    if answer==z3.unknown:return finish('UNKNOWN_CENSORED',reason=solver.reason_unknown(),complete=True)
    if answer==z3.unsat:
        positions={name:i for i,name in enumerate(group_names)};core=[str(x) for x in solver.unsat_core()];assert core and len(set(core))==len(core) and set(core)<=set(positions);negative_core=sorted(positions[name] for name in core)
        return finish('IMPOSSIBLE',reason='COMPLETE_TRACKED_BOOLEAN_CARDINALITY_FORMULA',complete=True)
    model=solver.model();true={p for p,x in literals.items() if z3.is_true(model.eval(x,model_completion=True))};needed=set(base);chosen=[]
    for group in normalized:
        i=next(i for i,r in enumerate(group) if all(p in true for p in r));chosen.append(i);needed.update(group[i])
    key=dict(needed);assert len(key)==len(needed)==len(set(key.values()));unused=[u for u in units if u not in key]
    w=dict(bindings=[[u,key[u]] for u in sorted(key)],unassigned_units=unused,full_completion_count=math.perm(D-len(key),len(unused)),chosen_input_row_indices=chosen,incidental_boolean_assignments_removed=True,one_partial_existence_witness_not_full_key_enumeration=True)
    return finish('POSSIBLE',w,complete=True)
