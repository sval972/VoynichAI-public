"""Exact word-window diagnostics; never certify independent provenance."""
from collections import defaultdict

def index_windows(rows, width):
    if type(width) is not int or width < 1:
        raise ValueError('Positive window width required')
    result=defaultdict(list)
    for identity, words in rows:
        if not isinstance(words,list) or any(type(w) is not str or not w for w in words):
            raise ValueError('Nonempty literal word strings required')
        for start in range(len(words)-width+1):
            result[tuple(words[start:start+width])].append([identity,start])
    return dict(result)

def shared_windows(left,right,width):
    a=index_windows(left,width);b=index_windows(right,width)
    return [dict(words=list(key),left=a[key],right=b[key]) for key in sorted(a.keys() & b.keys())]
