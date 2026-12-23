"""Exact necessary final-form count constraints; no language or glyph inference."""
from collections import Counter

def constraint_graph(words):
    if not words or any(not w for w in words):raise ValueError('Nonempty corpus and words required')
    alphabet=sorted({u for w in words for u in w});index={u:i for i,u in enumerate(alphabet)};repeated={};edges={};frequency=Counter()
    for wi,word in enumerate(words):
        c=Counter(index[u] for u in word);frequency.update(c)
        for i,n in sorted(c.items()):
            if n>1:repeated.setdefault(i,wi)
        present=sorted(c)
        for a,i in enumerate(present):
            for j in present[a+1:]:edges.setdefault((i,j),wi)
    return dict(alphabet=alphabet,frequency=[frequency[i] for i in range(len(alphabet))],repeated=[[i,w] for i,w in sorted(repeated.items())],edges=[[i,j,w] for (i,j),w in sorted(edges.items())],eligible=[i for i in range(len(alphabet)) if i not in repeated])

def solve_graph(g,node_cap=2000000):
    adjacent={i:set() for i in g['eligible']}
    for i,j,_ in g['edges']:
        if i in adjacent and j in adjacent:adjacent[i].add(j);adjacent[j].add(i)
    states=0;alpha=-1;maximum=None;nmax=0;five=[];by_size=Counter()
    def visit(chosen,available):
        nonlocal states,alpha,maximum,nmax
        states+=1
        if states>node_cap:raise RuntimeError('Registered node cap exceeded; incomplete')
        k=len(chosen);by_size[k]+=1
        if k>alpha:alpha=k;maximum=list(chosen);nmax=1
        elif k==alpha:nmax+=1
        if k==5:five.append(list(chosen))
        for pos,i in enumerate(available):visit(chosen+[i],[j for j in available[pos+1:] if j not in adjacent[i]])
    visit([],g['eligible'])
    return dict(alpha=alpha,first_maximum=maximum,maximum_count=nmax,five_sets=five,sets_by_size={str(k):n for k,n in sorted(by_size.items())},visited_states=states)

def capacity(n,alpha,ordinary=22,final=5):
    if min(n,alpha,ordinary,final)<0 or alpha>n:raise ValueError('Invalid capacity')
    required=max(0,n-ordinary);inventory=n<=ordinary+final
    return dict(observed_symbols=n,required_observed_finals=required,inventory_fits=inventory,missing_allowed_feasible=inventory and alpha>=required,observed_five_feasible=inventory and alpha>=final,pure_five_set_feasible=alpha>=final,vacuous_if_all_finals_absent=n<=ordinary)
