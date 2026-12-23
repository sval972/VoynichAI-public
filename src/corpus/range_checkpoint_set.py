"""Validate indexed complete byte ranges, including out-of-order checkpoints."""
import re


def reconcile(plan,records):
    position=0
    for a,b in plan:
        if type(a) is not int or type(b) is not int or a!=position or b<a:raise ValueError('Contiguous nonempty ordered range plan required')
        position=b+1
    if not plan:raise ValueError('Nonempty source plan required')
    indexed={}
    for r in records:
        i=r['index']
        if type(i) is not int or not 0<=i<len(plan) or i in indexed:raise ValueError('Unique in-plan checkpoint index required')
        a,b=plan[i]
        if r['start']!=a or r['end']!=b or r['bytes']!=b-a+1 or not isinstance(r['sha256'],str) or re.fullmatch('[0-9a-f]{64}',r['sha256']) is None:raise ValueError('Exact range, length and digest metadata required')
        indexed[i]=r
    prefix=0
    for i in range(len(plan)):
        if i not in indexed:break
        prefix=plan[i][1]+1
    return dict(records=[indexed[i] for i in sorted(indexed)],missing_indices=[i for i in range(len(plan)) if i not in indexed],durable_bytes=sum(r['bytes'] for r in indexed.values()),contiguous_prefix_bytes=prefix,complete=len(indexed)==len(plan),total_bytes=position)
