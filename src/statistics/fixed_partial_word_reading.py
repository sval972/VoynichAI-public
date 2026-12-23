"""One word equation under fixed injective partial code, with honest censorship."""
import math

def candidate_reading(word,raw,units,alphabet,partial,max_nodes=100000):
    if not isinstance(word,(list,tuple)) or not word or len(word)>128 or any(type(u) is not int or u not in units for u in word):
        raise ValueError('Bounded literal unit word required')
    if not isinstance(raw,str) or not raw or len(raw)>128 or not set(raw)<=set(alphabet):
        raise ValueError('Bounded literal raw required')
    if len(set(units))!=len(units) or not units or len(units)>64 or any(type(u) is not int for u in units):
        raise ValueError('Distinct unit inventory required')
    if not alphabet or len(set(alphabet))!=len(alphabet) or any(not isinstance(c,str) or len(c)!=1 for c in alphabet):
        raise ValueError('Literal atom alphabet required')
    p=dict(partial)
    if len(p)!=len(partial) or not set(p)<=set(units) or len(set(p.values()))!=len(p) or any(not isinstance(v,str) or not 1<=len(v)<=2 or not set(v)<=set(alphabet) for v in p.values()):
        raise ValueError('Injective bounded partial map required')
    if type(max_nodes) is not int or max_nodes<1:raise ValueError('Positive node cap required')
    D=len(alphabet)+len(alphabet)**2
    if D>4096:raise ValueError('Domain outside qualification scope')
    if D<len(units):return dict(status='COMPLETE_IMPOSSIBLE',bindings=None,nodes=0,full_completion_count=0,reason='GLOBAL_CAPACITY')
    key=dict(p);owner={v:u for u,v in key.items()};nodes=0;censored=False;answer=None
    def visit(i,j):
        nonlocal nodes,censored,answer
        if nodes>=max_nodes:censored=True;return False
        nodes+=1
        if i==len(word):
            if j==len(raw):answer=dict(key);return True
            return False
        tail=word[i:];lo=sum(len(key[u]) if u in key else 1 for u in tail);hi=sum(len(key[u]) if u in key else 2 for u in tail)
        if not lo<=len(raw)-j<=hi:return False
        u=word[i]
        if u in key:
            value=key[u]
            return raw.startswith(value,j) and visit(i+1,j+len(value))
        for n in [1,2]:
            value=raw[j:j+n]
            if len(value)!=n or value in owner:continue
            key[u]=value;owner[value]=u
            found=visit(i+1,j+n)
            del key[u];del owner[value]
            if found:return True
            if censored:return False
        return False
    visit(0,0)
    if answer is not None:
        b=len(answer);return dict(status='COMPLETE_POSSIBLE',bindings=[[u,answer[u]] for u in sorted(answer)],nodes=nodes,full_completion_count=math.perm(D-b,len(units)-b),reason=None)
    return dict(status='CENSORED' if censored else 'COMPLETE_IMPOSSIBLE',bindings=None,nodes=nodes,full_completion_count=None if censored else 0,reason='NODE_CAP' if censored else 'EXHAUSTED_WORD_PARTITIONS')

