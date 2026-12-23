"""Independent nearest-nonempty-literal teacher and block-wise shape oracle."""
def decode(units,key,eligible,initial):
    result=[];last=initial
    for i,u in enumerate(units):
        value=key[u]
        if value is None:
            earlier=[key[units[j]] for j in range(i) if key[units[j]] is not None and key[units[j]]!='']
            c=earlier[-1][-1] if earlier else initial
            if c not in eligible:return dict(status='UNDEFINED_COPY_CONTEXT',text=None,failed_position=i,final_memory=last)
            result.append(c);last=c
        elif value!='':result.append(value);last=value[-1]
    return dict(status='DEFINED',text=''.join(result),failed_position=None,final_memory=last)

def accepted(word,root,e,roles,L):
    actions=[roles[u] for u in root];copies=sum(a=='COPY' for a in actions);literals=sum(a=='LITERAL' for a in actions)
    if len(word)%e:return False
    d=len(word)//e
    if d<copies+literals or d>copies+L*literals:return False
    if literals==0:
        if copies==0:return not word
        return len(word)==e*copies and len(set(word))==1
    prefix=[]
    for action in actions:
        if action=='LITERAL':break
        if action=='COPY':prefix.append(action)
    r=len(prefix);blocks=[word[j*d:(j+1)*d] for j in range(e)];tail=blocks[0][r:]
    if not tail:return False
    if r and len(set(blocks[0][:r]))!=1:return False
    return all(b[r:]==tail and all(c==tail[-1] for c in b[:r]) for b in blocks[1:])
