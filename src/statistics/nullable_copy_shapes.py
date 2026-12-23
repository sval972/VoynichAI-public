"""Nullable multi-copy necessary shape; NULL preserves immediate output memory."""
def decode_nullable(units,key,eligible,initial=None):
    if initial is not None and (not isinstance(initial,str) or len(initial)!=1):raise ValueError('Invalid initial character')
    if any(v is not None and not isinstance(v,str) for v in key.values()):raise ValueError('Literal value must be a string, including epsilon')
    memory=initial;pieces=[]
    for i,u in enumerate(units):
        if u not in key:raise ValueError('Unknown source unit')
        value=key[u]
        if value is None:
            if memory is None or memory not in eligible:return dict(status='UNDEFINED_COPY_CONTEXT',text=None,failed_position=i,final_memory=memory)
            pieces.append(memory)
        elif value:
            pieces.append(value);memory=value[-1]
    return dict(status='DEFINED',text=''.join(pieces),failed_position=None,final_memory=memory)

def nullable_parameters(root,exponent,roles,L):
    if not root or type(exponent) is not int or exponent<2 or type(L) is not int or L<1:raise ValueError('Invalid root/exponent/bound')
    if any(u not in roles for u in root) or any(r not in ['NULL','COPY','LITERAL'] for r in roles.values()):raise ValueError('Invalid role assignment')
    kinds=[roles[u] for u in root];k=kinds.count('COPY');t=kinds.count('LITERAL');r=0
    for role in kinds:
        if role=='LITERAL':break
        if role=='COPY':r+=1
    return dict(root_units=list(root),exponent=exponent,roles=dict(roles),L=L,
                copy_positions=k,literal_positions=t,null_positions=kinds.count('NULL'),
                initial_copy_outputs=r,minimum_block_length=k+t,maximum_block_length=k+L*t,
                null_unit_types=sum(roles[u]=='NULL' for u in set(root)))

def nullable_accepts(word,p):
    e=p['exponent'];d,remainder=divmod(len(word),e)
    if remainder or not p['minimum_block_length']<=d<=p['maximum_block_length']:return False
    if p['literal_positions']==0:
        k=p['copy_positions']
        return word=='' if k==0 else len(word)==e*k and len(set(word))==1
    r=p['initial_copy_outputs'];tail=word[r:d]
    if not tail:return False
    return word==word[0]*r+tail+(tail[-1]*r+tail)*(e-1)

def nullable_signature(p):
    return (p['exponent'],p['copy_positions'],p['literal_positions'],
            p['initial_copy_outputs'],p['L'])

def role_union(role_results):
    if not role_results:raise ValueError('At least one role assignment required')
    contributing=[r for r in role_results if r['neighbor_source_row_ids']]
    return dict(neighbor_source_row_ids=sorted({i for r in contributing for i in r['neighbor_source_row_ids']}),
                supported_role_assignments=len(contributing),
                minimum_null_unit_types=min((r['null_unit_types'] for r in contributing),default=None),
                status='WEAK_WORD_ROLE_UNION_PASS' if contributing else 'NO_WORD_ROLE_UNION_NEIGHBOR')
