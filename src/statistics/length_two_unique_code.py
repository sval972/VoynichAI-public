"""Exact global unique-decodability criterion for distinct codewords length1/2.

Empty partial codebooks are allowed. Literal characters are formal atoms.
"""
from collections import deque

def decide_length_two(codewords):
    if not isinstance(codewords,(list,tuple,set,frozenset)) or len(codewords)>64 or any(type(w) is not str or not 1<=len(w)<=2 for w in codewords) or len(set(codewords))!=len(codewords):raise ValueError('At most64 distinct literal length1/2 codewords required')
    singletons={w for w in codewords if len(w)==1};edges=sorted((w[0],w[1]) for w in codewords if len(w)==2);following={}
    for a,b in edges:following.setdefault(a,[]).append(b)
    paths={};queue=deque()
    for a in sorted(singletons):
        for b in following.get(a,[]):
            if b not in paths:paths[b]=(a,b);queue.append(b)
    while queue:
        a=queue.popleft()
        for b in following.get(a,[]):
            if b not in paths:paths[b]=paths[a]+(b,);queue.append(b)
    terminals=sorted(singletons&set(paths));collision=None
    if terminals:
        path=paths[terminals[0]];last=len(path)-1;left=[path[0]]+[path[i]+path[i+1] for i in range(1,last,2)];right=[path[i]+path[i+1] for i in range(0,last,2)]
        if last%2:left.append(path[-1])
        else:right.append(path[-1])
        text=''.join(path);assert left!=right and ''.join(left)==''.join(right)==text and set(left+right)<=set(codewords);collision=dict(text=text,left_codewords=left,right_codewords=right,positive_length_singleton_to_singleton_path=list(path))
    return dict(status='COMPLETE',uniquely_decodable=not terminals,singletons=sorted(singletons),double_edges=[list(e) for e in edges],positive_reachable_atoms=sorted(paths),collision=collision,scope='LITERAL_LENGTH_ONE_OR_TWO_ONLY')
