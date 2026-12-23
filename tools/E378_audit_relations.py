"""Fixed-order relational joins; independent of E376 word-MRV solver."""
from collections import defaultdict

def profile(word):
    return len(word),tuple(word[i]==word[j] for i in range(len(word)) for j in range(i))

def join(queries, domains, state_cap=200000, check=lambda:None):
    if not queries or len(queries)!=len(domains) or state_cap<1:raise ValueError('Invalid relation input')
    tables=[]
    for query,words in zip(queries,domains):
        rows=set()
        for word in words:
            if profile(query)!=profile(word):raise ValueError('Domain equality profile mismatch')
            rows.add(tuple(sorted(set(zip(query,word)))))
        tables.append(sorted(rows))
    order=sorted(range(len(queries)),key=lambda i:(len(tables[i]),i))
    states={()};counts=[];attempts=0
    for i in order:
        if not states:counts.append(0);continue
        mapped={c for c,p in next(iter(states))}
        domain={c for c,p in tables[i][0]} if tables[i] else set()
        shared=sorted(mapped&domain);bucket=defaultdict(list)
        for row in tables[i]:
            m=dict(row);bucket[tuple(m[c] for c in shared)].append(m)
        out=set()
        for state in sorted(states):
            left=dict(state)
            for right in bucket.get(tuple(left[c] for c in shared),[]):
                attempts+=1
                if attempts%10000==0:check()
                merged=dict(left);merged.update(right)
                if len(set(merged.values()))!=len(merged):continue
                out.add(tuple(sorted(merged.items())))
                if len(out)>state_cap:
                    return dict(status='CENSORED_AUDIT',keys=None,stage_counts=counts,order=order)
        states=out;counts.append(len(states));check()
    return dict(status='COMPLETE',keys=[[list(p) for p in k] for k in sorted(states)],stage_counts=counts,order=order)
