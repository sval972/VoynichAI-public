"""Exact known-target route counts; not a sequence decoder or confidence."""
from tools.E386_sequence_graph import validate_graph
def count(n,edges,target):
    es=validate_graph(n,edges,0)
    if not isinstance(target,(list,tuple)) or any(type(k) is not str or not k for k in target):raise ValueError('Explicit ordered nonempty literal identities required')
    length=len(target);states=[[0]*(length+1) for i in range(n+1)];states[0][0]=1
    by=[[] for i in range(n+1)]
    for a,b,label in es:by[a].append((b,label))
    for a in range(n):
        for position,value in enumerate(states[a]):
            if not value:continue
            for b,label in by[a]:
                if label is None:states[b][position]+=value
                elif position<length and label==target[position]:states[b][position+1]+=value
    return states[n][length]
