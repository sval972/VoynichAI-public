"""Fixed-order relational audit, derived from preserved E377 audit method."""
from collections import defaultdict
import time

def profile(word):return len(word),tuple(word[i]==word[j] for i in range(len(word)) for j in range(i))

def join(queries,words,state_cap=10000,attempt_cap=1000000,seconds=180):
    started=time.monotonic();by=defaultdict(list)
    for word in sorted(set(words)):by[profile(word)].append(word)
    tables=[]
    for query in queries:
        rows=[]
        for word in by[profile(query)]:
            pairs=dict(zip(query,word));assert len(pairs)==len(set(pairs.values()));rows.append(tuple(sorted(pairs.items())))
        tables.append(rows)
    order=sorted(range(len(queries)),key=lambda i:(len(tables[i]),i));states={()};stages=[];attempts=0
    for i in order:
        if not states:stages.append(0);continue
        if time.monotonic()-started>seconds:return dict(status='CENSORED_AUDIT_TIME',keys=None,stages=stages,attempts=attempts)
        mapped={c for c,p in next(iter(states))};domain={c for c,p in tables[i][0]} if tables[i] else set();shared=sorted(mapped&domain);buckets=defaultdict(list)
        for row in tables[i]:
            mapping=dict(row);buckets[tuple(mapping[c] for c in shared)].append(mapping)
        joined=set()
        for state in states:
            left=dict(state)
            for right in buckets.get(tuple(left[c] for c in shared),[]):
                attempts+=1
                if attempts>attempt_cap:return dict(status='CENSORED_AUDIT_ATTEMPTS',keys=None,stages=stages,attempts=attempts)
                merged=dict(left);merged.update(right)
                if len(set(merged.values()))!=len(merged):continue
                joined.add(tuple(sorted(merged.items())))
                if len(joined)>state_cap:return dict(status='CENSORED_AUDIT_STATES',keys=None,stages=stages,attempts=attempts)
        states=joined;stages.append(len(states))
    return dict(status='COMPLETE',keys=[[list(p) for p in k] for k in sorted(states)],stages=stages,attempts=attempts,seconds=time.monotonic()-started)
