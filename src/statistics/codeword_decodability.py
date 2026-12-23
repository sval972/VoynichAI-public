"""Finite dangling-remainder test for uniquely decodable nonempty codewords."""
from collections import deque

def validate(codewords):
    if not isinstance(codewords,(list,tuple,set,frozenset)) or not codewords or any(type(w) is not str or not w or len(w)>64 for w in codewords) or len(codewords)>64:raise ValueError('One to64 literal nonempty codewords, length<=64 required')
    if len(set(codewords))!=len(codewords):raise ValueError('Duplicate codewords/aliases are outside this injective scope')
    return tuple(sorted(codewords))

def remainder_decision(codewords,max_states=4096):
    words=validate(codewords)
    if type(max_states) is not int or max_states<1:raise ValueError('Positive state bound required')
    initial={b[len(a):] for a in words for b in words if a!=b and b.startswith(a)};seen=set(initial);todo=deque(sorted(initial));processed=[]
    if len(seen)>max_states:return dict(status='CENSORED',uniquely_decodable=None,initial_remainders=sorted(initial),reachable_remainders=sorted(seen),processed_remainders=[],terminal=None)
    while todo:
        residual=todo.popleft();processed.append(residual)
        if residual in words:return dict(status='COMPLETE',uniquely_decodable=False,initial_remainders=sorted(initial),reachable_remainders=sorted(seen),processed_remainders=processed,terminal=residual)
        following=set()
        for word in words:
            if residual.startswith(word):following.add(residual[len(word):])
            if word.startswith(residual):following.add(word[len(residual):])
        if '' in following:return dict(status='COMPLETE',uniquely_decodable=False,initial_remainders=sorted(initial),reachable_remainders=sorted(seen),processed_remainders=processed,terminal='')
        for value in sorted(following-seen):
            if len(seen)>=max_states:return dict(status='CENSORED',uniquely_decodable=None,initial_remainders=sorted(initial),reachable_remainders=sorted(seen),processed_remainders=processed,terminal=None)
            seen.add(value);todo.append(value)
    return dict(status='COMPLETE',uniquely_decodable=True,initial_remainders=sorted(initial),reachable_remainders=sorted(seen),processed_remainders=processed,terminal=None)

def all_word_parses(text,key,max_nodes=100000,max_parses=1024):
    if type(text) is not str or not text or len(text)>128 or not isinstance(key,dict) or any(type(k) is not int or k<0 for k in key):raise ValueError('Bounded literal nonempty word and nonnegative integer key required')
    validate(list(key.values()))
    if any(type(v) is not int or v<1 for v in [max_nodes,max_parses]):raise ValueError('Positive parse bounds required')
    stack=[(0,())];parses=[];nodes=0;censored=False
    while stack:
        if nodes>=max_nodes:censored=True;break
        pos,path=stack.pop();nodes+=1
        if pos==len(text):
            parses.append(list(path))
            if len(parses)>=max_parses:censored=True;break
            continue
        for unit,value in sorted(key.items(),reverse=True):
            if text.startswith(value,pos):stack.append((pos+len(value),path+(unit,)))
    return dict(status='CENSORED' if censored else 'COMPLETE',parses=parses,nodes=nodes,unique_parse=not censored and len(parses)==1)
