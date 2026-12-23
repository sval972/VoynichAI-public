"""Iterative typed path/value ledger, independent of recursive comparator A."""
import math
def ledger(value):
    stack=[((),value)];out=[]
    while stack:
        path,v=stack.pop();t=type(v)
        if t is dict:
            assert all(type(k) is str for k in v);keys=sorted(v);out.append((path,'object',tuple(keys)));stack.extend((path+(('key',k),),v[k]) for k in reversed(keys))
        elif t is list:
            out.append((path,'array',len(v)));stack.extend((path+(('index',i),),v[i]) for i in reversed(range(len(v))))
        elif t is type(None):out.append((path,'null',None))
        elif t is bool:out.append((path,'Boolean',v))
        elif t is int:out.append((path,'integer',v))
        elif t is float:
            assert math.isfinite(v);out.append((path,'finite_float',v))
        elif t is str:out.append((path,'string',v))
        else:raise TypeError('Unsupported non-JSON tree')
    return out
def check(actual,expected):
    assert ledger(actual)==ledger(expected);return True
