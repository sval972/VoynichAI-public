"""Narrow header boundary; no generic coercion or duplicate-key loss."""
import json,math

def headers(pairs):
    assert type(pairs) is list
    out=[]
    for pair in pairs:
        assert type(pair) is tuple and len(pair)==2 and all(type(v) is str for v in pair)
        out.append([pair[0],pair[1]])
    return out

def tree(value):
    t=type(value)
    if t in [type(None),bool,int,str]:return True
    if t is float:assert math.isfinite(value);return True
    if t is list:
        for v in value:tree(v)
        return True
    assert t is dict and all(type(k) is str for k in value)
    for v in value.values():tree(v)
    return True

def encode(value):
    assert tree(value);return json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')+b'\n'

def decode(raw):
    assert type(raw) is bytes and raw.isascii()
    def pairs(items):
        d={}
        for k,v in items:assert k not in d;d[k]=v
        return d
    def constant(v):raise ValueError('Nonfinite JSON constant')
    value=json.loads(raw,object_pairs_hook=pairs,parse_constant=constant);assert tree(value);return value

def persist(path,value):
    raw=encode(value);path.open('xb').write(raw);stored=decode(path.read_bytes());return stored
