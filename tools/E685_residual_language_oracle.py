"""Independent output-prefix union on original lattice residuals, no NFA builder."""
from functools import lru_cache
from fractions import Fraction
from tools.E678_independent_supplied import projected

def mass_oracle(lattice, prior, limit=100000):
    if lattice['any_reachable_unknown']: return None, None
    layers=lattice['layers'];seen=set()
    @lru_cache(None)
    def expand(residuals):
        # Residual: (next layer, cipher memory after current arc, unconsumed output).
        pending=list(residuals);closed=set(residuals);accept=False;by_char={}
        while pending:
            pos,memory,text=pending.pop()
            if text:
                by_char.setdefault(text[0],set()).add((pos,memory,text[1:]))
            elif pos==len(layers):
                assert memory in lattice['final_states'];accept=True
            else:
                for arc in reversed(layers[pos]['arcs']):
                    if arc['before']!=memory:continue
                    assert arc['output'] is not None
                    nxt=(pos+1,arc['after'],projected(arc['output']))
                    if nxt not in closed:closed.add(nxt);pending.append(nxt)
        return accept,tuple((c,frozenset(states)) for c,states in sorted(by_char.items()))
    @lru_cache(None)
    def walk(residuals,context):
        seen.add((residuals,context))
        if len(seen)>limit:raise RuntimeError('Independent state limit')
        accept,branches=expand(residuals)
        mass=prior.probability(context,'<EOS>') if accept else Fraction(0)
        n=int(accept)
        for c,rest in branches:
            ctx,p=prior.emit(context,c);value,count=walk(rest,ctx)
            mass+=p*value;n+=count
        return mass,n
    return walk(frozenset([(0,lattice['initial_state'],'')]),prior.initial)

def distance_oracle(a,b):
    # Full matrix anti-diagonal implementation, separate from producer row scan.
    d={(i,0):i for i in range(len(a)+1)}
    d.update({(0,j):j for j in range(len(b)+1)})
    for diagonal in range(2,len(a)+len(b)+1):
        for i in range(max(1,diagonal-len(b)),min(len(a),diagonal-1)+1):
            j=diagonal-i
            d[i,j]=min(d[i-1,j]+1,d[i,j-1]+1,d[i-1,j-1]+(a[i-1]!=b[j-1]))
    return d[len(a),len(b)]
