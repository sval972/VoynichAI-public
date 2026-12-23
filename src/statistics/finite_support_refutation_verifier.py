"""Literal postorder refutation checking, no search or decision-engine imports."""
import json,hashlib,time,math

def verify_refutation(unit_inventory,atom_alphabet,groups,refutation,
                      base_bindings=(),max_codeword_length=2,max_seconds=60):
    start=time.monotonic();units=unit_inventory;alphabet=atom_alphabet;L=max_codeword_length
    def result(status,reason=None,nodes=0):return dict(status=status,reason=reason,checked_nodes=nodes,seconds=time.monotonic()-start,no_search_or_decision_engine_import=True)
    if not isinstance(units,(list,tuple)) or not 1<=len(units)<=64 or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Distinct bounded units required')
    if not isinstance(alphabet,(list,tuple)) or not 1<=len(alphabet)<=4096 or len(set(alphabet))!=len(alphabet) or any(type(a) is not str or len(a)!=1 or 0xd800<=ord(a)<=0xdfff for a in alphabet):raise ValueError('Distinct scalar atoms required')
    if type(L) is not int or not 1<=L<=8 or not math.isfinite(max_seconds) or not 0<max_seconds<=600:raise ValueError('Qualified lengths/budgets required')
    D=sum(len(alphabet)**n for n in range(1,L+1))
    if D>2**31 or not isinstance(groups,(list,tuple)) or len(groups)>128 or any(not isinstance(g,(list,tuple)) or len(g)>100000 for g in groups) or sum(map(len,groups))>1000000:raise ValueError('Bounded finite table scope required')
    uset=set(units);aset=set(alphabet)
    def binding(row):
        if not isinstance(row,(list,tuple)) or len(row)>64 or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or p[0] not in uset or type(p[1]) is not str or not 1<=len(p[1])<=L or not set(p[1])<=aset for p in row):raise ValueError('Literal bounded partial key required')
        k=dict(row)
        if len(k)!=len(row) or len(k)!=len(set(k.values())):raise ValueError('Injective partial key required')
        return k
    base=binding(base_bindings);canonical=[];indices=[]
    for group in groups:
        unique={}
        for i,row in enumerate(group):
            k=binding(row);signature=tuple(sorted(k.items()))
            if signature not in unique:unique[signature]=(i,k)
        canonical.append({i:k for i,k in unique.values()})
    payload=dict(unit_inventory=list(units),atom_alphabet=list(alphabet),groups=[[[[u,v] for u,v in row] for row in group] for group in groups],base_bindings=[[u,v] for u,v in base_bindings],max_codeword_length=L);digest=hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')).hexdigest()
    if not isinstance(refutation,dict) or refutation.get('format')!='FINITE_SUPPORT_REFUTATION_V1' or refutation.get('predicate_sha256')!=digest:return result('INVALID','FORMAT_OR_PREDICATE_DIGEST')
    if time.monotonic()-start>=max_seconds:return result('UNKNOWN_CENSORED','VERIFICATION_TIME_CAP')
    if refutation.get('kind')=='CAPACITY':return result('VERIFIED' if D<len(units) and refutation.get('original_domain')==D and refutation.get('unit_count')==len(units) else 'INVALID','LITERAL_ORIGINAL_CAPACITY')
    nodes=refutation.get('nodes');root=refutation.get('root_id')
    if refutation.get('kind')!='DAG' or not isinstance(nodes,list) or not 1<=len(nodes)<=100000 or type(root) is not int or not 0<=root<len(nodes):return result('INVALID','DAG_BOUNDS')
    proven=[];nodekeys=[]
    try:
        for ni,node in enumerate(nodes):
            if time.monotonic()-start>=max_seconds:return result('UNKNOWN_CENSORED','VERIFICATION_TIME_CAP',ni)
            if not isinstance(node,dict):return result('INVALID','NODE_TYPE',ni)
            key=binding(node.get('bindings'));factor=node.get('factor_index');children=node.get('children')
            if any(key.get(u)!=v for u,v in base.items()) or type(factor) is not int or not 0<=factor<len(canonical) or not isinstance(children,list):return result('INVALID','BASE_OR_FACTOR',ni)
            edges={}
            for edge in children:
                if not isinstance(edge,list) or len(edge)!=2 or any(type(v) is not int for v in edge):return result('INVALID','EDGE_TYPE',ni)
                row,child=edge
                if row in edges or not 0<=child<ni:return result('INVALID','DUPLICATE_OR_NONPOSTORDER_CHILD',ni)
                edges[row]=child
            owners={v:u for u,v in key.items()};compatible=set()
            for row,rk in canonical[factor].items():
                if any((u in key and key[u]!=v) or (v in owners and owners[v]!=u) for u,v in rk.items()):continue
                compatible.add(row)
                if row not in edges:return result('INVALID','OMITTED_COMPATIBLE_BRANCH',ni)
                child=edges[row];union=dict(key);union.update(rk)
                if not proven[child] or nodekeys[child]!=union:return result('INVALID','CHILD_NOT_EXACT_ASSIGNMENT_UNION',ni)
            if set(edges)!=compatible:return result('INVALID','EXTRA_OR_CONFLICTING_BRANCH',ni)
            proven.append(True);nodekeys.append(key)
        if nodekeys[root]!=base:return result('INVALID','ROOT_IS_NOT_EXACT_BASE',len(nodes))
    except (ValueError,TypeError,KeyError,IndexError):return result('INVALID','MALFORMED_LITERAL_NODE',len(proven))
    return result('VERIFIED',nodes=len(nodes))
