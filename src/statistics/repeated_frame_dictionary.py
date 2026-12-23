"""Finite literal inventory for two injective repeated-unit word frames.

Forward frames: a b a c and a d a c. Reversed: c a b a and c a d a.
This is dictionary compatibility, never word meaning or physical unit truth.
"""
from collections import defaultdict


def enumerate_frames(vocabulary, direction, max_expansion=16, max_local_rows=100000,
                     max_solutions=100000):
    if direction not in ('FORWARD','REVERSED_UNITS'):raise ValueError('Explicit direction required')
    if any(type(v) is not int or v<1 for v in [max_expansion,max_local_rows,max_solutions]):raise ValueError('Positive integer bounds required')
    if any(type(w) is not str or not w for w in vocabulary):raise ValueError('Literal nonempty vocabulary required')
    words=sorted(set(vocabulary));rows=[];attempts=0;censored=False
    for word in words:
        if not 4<=len(word)<=4*max_expansion:continue
        for na in range(1,min(max_expansion,(len(word)-2)//2)+1):
            for nb in range(1,min(max_expansion,len(word)-2*na-1)+1):
                nc=len(word)-2*na-nb
                if not 1<=nc<=max_expansion:continue
                attempts+=1
                if direction=='FORWARD':
                    a=word[:na];b=word[na:na+nb];c=word[2*na+nb:]
                    if word[na+nb:2*na+nb]!=a:continue
                else:
                    c=word[:nc];a=word[nc:nc+na];b=word[nc+na:nc+na+nb]
                    if word[-na:]!=a:continue
                if len({a,b,c})!=3:continue
                rows.append(dict(word=word,a=a,b=b,c=c))
                if len(rows)>=max_local_rows:censored=True;break
            if censored:break
        if censored:break
    groups=defaultdict(list)
    for row in rows:groups[(row['a'],row['c'])].append(row)
    solutions=[];joins=0;key_cap=False
    for common in sorted(groups):
        for left in groups[common]:
            for right in groups[common]:
                joins+=1
                if left['b']==right['b']:continue
                a,c=common;solutions.append(dict(key=[[0,a],[1,left['b']],[2,right['b']],[3,c]],words=[left['word'],right['word']]))
                if len(solutions)>=max_solutions:key_cap=True;break
            if key_cap:break
        if key_cap:break
    return dict(status='CENSORED' if censored or key_cap else 'COMPLETE',local_rows=rows,
                solutions=solutions,solutions_found=len(solutions),decomposition_attempts=attempts,
                join_checks=joins,local_censored=censored,key_censored=key_cap,
                direction=direction,not_historical_reading=True)
