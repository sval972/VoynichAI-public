"""Independent literal split relations and natural join for unused-word codes."""
import itertools

def word_relation(word, raw, max_length):
    rows=set()
    # Literal cut positions, not incremental assignment from the production DFS.
    for cuts in itertools.combinations(range(1,len(raw)),len(word)-1):
        edges=(0,)+cuts+(len(raw),)
        values=[raw[a:b] for a,b in zip(edges,edges[1:])]
        if any(not 1<=len(v)<=max_length for v in values):continue
        key={};valid=True
        for unit,value in zip(word,values):
            if unit in key and key[unit]!=value:valid=False;break
            key[unit]=value
        if valid and len(set(key.values()))==len(key):rows.add(tuple(sorted(key.items())))
    return sorted(rows)

def infer_relations(words, observations, inventory, alphabet, max_length,
                    max_states=100000, max_attempts=1000000):
    if any(not w or any(u not in inventory for u in w) for w in words):raise ValueError('Literal inventory mismatch')
    if any(not raw or any(c not in alphabet for c in raw) for raw in observations):raise ValueError('Literal atom mismatch')
    domain=sum(len(alphabet)**n for n in range(1,max_length+1))
    if domain<len(inventory):return dict(status='COMPLETE',families=[],relations=[],attempts=0)
    relations=[dict(raw=raw,rows=sorted({row for word in words for row in word_relation(word,raw,max_length)})) for raw in sorted(set(observations))]
    states={()};attempts=0
    for relation in relations:
        joined=set()
        for state in sorted(states):
            for row in relation['rows']:
                if attempts>=max_attempts:return dict(status='CENSORED',families=[],relations=relations,attempts=attempts,completed_raw_count=relations.index(relation),partial_join_states=[list(s) for s in sorted(states)],stop_reason='ATTEMPT_CAP')
                attempts+=1;a=dict(state);b=dict(row)
                if any(u in a and a[u]!=v for u,v in b.items()):continue
                a.update(b)
                if len(set(a.values()))!=len(a):continue
                joined.add(tuple(sorted(a.items())))
                if len(joined)>max_states:return dict(status='CENSORED',families=[],relations=relations,attempts=attempts,completed_raw_count=relations.index(relation),partial_join_states=[list(s) for s in sorted(joined)],stop_reason='STATE_CAP')
        # Every retained map already explains all processed raw types. A weaker
        # map dominates a stricter map for every future unrestricted completion.
        minimal=[]
        for state in sorted(joined,key=lambda s:(len(s),s)):
            if not any(set(previous)<=set(state) for previous in minimal):minimal.append(state)
        states=set(minimal)
    return dict(status='COMPLETE',families=[[list(p) for p in s] for s in sorted(states)],relations=relations,attempts=attempts)
