"""Independent literal cube proof checking; no decision/compiler/core imports."""
import json,hashlib,time,math


def verify_length_cube(units,alphabet,groups,proof,max_codeword_length=2,max_seconds=60):
    start=time.monotonic();L=max_codeword_length
    def result(s,reason=None,n=0):return dict(status=s,reason=reason,checked_nodes=n,seconds=time.monotonic()-start)
    if (not isinstance(units,(list,tuple)) or not 1<=len(units)<=64 or any(type(u) is not int or u<0 for u in units) or len(set(units))!=len(units)
        or not isinstance(alphabet,(list,tuple)) or not 1<=len(alphabet)<=4096 or any(type(a) is not str or len(a)!=1 or 0xd800<=ord(a)<=0xdfff for a in alphabet) or len(set(alphabet))!=len(alphabet)
        or type(L) is not int or L not in [1,2] or type(max_seconds) not in [int,float] or not math.isfinite(max_seconds) or not 0<max_seconds<=600):raise ValueError('Qualified literal scope required')
    if not isinstance(groups,(list,tuple)) or len(groups)>128 or any(not isinstance(g,(list,tuple)) or len(g)>100000 for g in groups) or sum(map(len,groups))>1000000:raise ValueError('Bounded original factors required')
    uset=set(units);aset=set(alphabet)
    def binding(row):
        if not isinstance(row,(list,tuple)) or len(row)>64 or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or p[0] not in uset or type(p[1]) is not str or not 1<=len(p[1])<=L or not set(p[1])<=aset for p in row):raise ValueError('Literal partial key required')
        k=dict(row)
        if len(k)!=len(row) or len(k)!=len(set(k.values())):raise ValueError('Injective partial key required')
        return k
    canonical=[]
    for group in groups:
        first={}
        for i,row in enumerate(group):first.setdefault(tuple(sorted(binding(row).items())),i)
        canonical.append({i:dict(row) for row,i in first.items()})
    payload=dict(unit_inventory=list(units),atom_alphabet=list(alphabet),groups=[[[[u,v] for u,v in row] for row in group] for group in groups],base_bindings=[],max_codeword_length=L)
    digest=hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')).hexdigest()
    if not isinstance(proof,dict) or proof.get('format')!='LENGTH_CUBE_REFUTATION_V1' or proof.get('predicate_sha256')!=digest:return result('INVALID','FORMAT_OR_ORIGINAL_FACTOR_DIGEST')
    assumptions=proof.get('assumptions')
    if (not isinstance(assumptions,list) or len(assumptions)>len(units) or any(not isinstance(p,list) or len(p)!=2 or type(p[0]) is not int or p[0] not in uset or type(p[1]) is not int or not 1<=p[1]<=L for p in assumptions)):return result('INVALID','LENGTH_ASSUMPTIONS')
    theta=dict(assumptions)
    if len(theta)!=len(assumptions):return result('INVALID','DUPLICATE_ASSUMPTIONS')
    if time.monotonic()-start>=max_seconds:return result('UNKNOWN_CENSORED','VERIFICATION_TIME_CAP')
    A=len(alphabet);D=sum(A**n for n in range(1,L+1));kind=proof.get('kind')
    if kind=='COMMON_CAPACITY':return result('VERIFIED' if not theta and D<len(units) and proof.get('original_domain')==D and proof.get('unit_count')==len(units) else 'INVALID','LITERAL_COMMON_CAPACITY')
    if kind=='LENGTH_CAPACITY':
        ell=proof.get('length');ok=type(ell) is int and 1<=ell<=L and sum(n==ell for n in theta.values())>A**ell
        return result('VERIFIED' if ok else 'INVALID','LITERAL_ASSUMED_LENGTH_CAPACITY')
    nodes=proof.get('nodes');root=proof.get('root_id')
    if kind!='DAG' or not isinstance(nodes,list) or not 1<=len(nodes)<=100000 or type(root) is not int or not 0<=root<len(nodes):return result('INVALID','DAG_BOUNDS')
    keys=[]
    try:
        for ni,node in enumerate(nodes):
            if time.monotonic()-start>=max_seconds:return result('UNKNOWN_CENSORED','VERIFICATION_TIME_CAP',ni)
            if not isinstance(node,dict):return result('INVALID','NODE_TYPE',ni)
            key=binding(node.get('bindings'));factor=node.get('factor_index');children=node.get('children')
            if any(u in theta and len(v)!=theta[u] for u,v in key.items()) or type(factor) is not int or not 0<=factor<len(canonical) or not isinstance(children,list):return result('INVALID','NODE_LENGTH_OR_FACTOR',ni)
            edges={}
            for edge in children:
                if not isinstance(edge,list) or len(edge)!=2 or any(type(v) is not int for v in edge):return result('INVALID','EDGE_TYPE',ni)
                row,child=edge
                if row in edges or not 0<=child<ni:return result('INVALID','DUPLICATE_OR_NONPOSTORDER_CHILD',ni)
                edges[row]=child
            owners={v:u for u,v in key.items()};wanted=set()
            for row,rk in canonical[factor].items():
                if any(u in theta and len(v)!=theta[u] for u,v in rk.items()):continue
                if any((u in key and key[u]!=v) or (v in owners and owners[v]!=u) for u,v in rk.items()):continue
                wanted.add(row)
                if row not in edges:return result('INVALID','OMITTED_COMPATIBLE_ORIGINAL_ROW',ni)
                union=dict(key);union.update(rk)
                if keys[edges[row]]!=union:return result('INVALID','CHILD_NOT_EXACT_UNION',ni)
            if set(edges)!=wanted:return result('INVALID','EXTRA_OR_FILTERED_EDGE',ni)
            keys.append(key)
        if keys[root]!={}:return result('INVALID','ROOT_NOT_EMPTY',len(nodes))
    except (ValueError,TypeError,KeyError,IndexError):return result('INVALID','MALFORMED_NODE',len(keys))
    return result('VERIFIED',n=len(nodes))
