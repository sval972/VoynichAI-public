"""Single frozen implication of one released E2315 stock. No linkage or text output."""
import sys
from pathlib import Path
import hashlib
import json
import re

HERE=Path(__file__).resolve()
sys.path.insert(0,str(HERE.parent))
import free_hull_limits as limits
import limited_piece_price as algorithm
import limited_piece_check as verifier

ROOT=HERE.parents[1]
PIN='7cf4b27b3e110816d560a9ff16d9c1b7c3944f3690dcaa1be94b908f668c2cda'
SELECT=('all_eight','measurements','single','2','optimal_inventory')
OUT=ROOT/'results/preparation/three_piece_stock'
LEX=re.compile(rb'"(?:[^"\\]|\\.)*"|[{}\[\],:]')


def section(raw,key):
    # The pinned producer wrote compact JSON objects. Skip all nested strings and braces,
    # never deserializing siblings or their names.
    needle=json.dumps(key).encode()
    assert raw[:1]==b'{' and raw[-1:]==b'}'
    depth=0
    start=end=None
    for m in LEX.finditer(raw):
        token=raw[m.start()]
        if token==34 and depth==1 and raw[m.end():m.end()+1]==b':' and m.group()==needle:
            assert start is None and raw[m.end()+1:m.end()+2]==b'{'
            start=m.end()+1
        if token in (123,91):
            depth+=1
        if token in (125,93):
            depth-=1
            if depth==1 and start is not None and end is None:
                end=m.end()
    assert depth==0 and start is not None and end is not None and start<end
    return raw[start:end]


def extract(raw,pin):
    assert hashlib.sha256(raw).hexdigest()==pin
    for key in SELECT:
        raw=section(raw,key)
    stock=json.loads(raw,object_pairs_hook=list)
    assert stock and all(re.fullmatch('[abcdefghijklmnopqrstuvxyz]+',w)
                         and type(v) is int and 1<=v<=30 for w,v in stock)
    assert sum(v for w,v in stock)==60
    assert stock==sorted(stock) and len(dict(stock))==len(stock)
    return tuple(w for w,v in stock)


def aggregate(words):
    result=algorithm.summarize(words,22,verifier)
    assert set(result)==set('count initial final rank charge charge_exceptions verified lower exceptions'.split())
    assert all(type(v) is int and 0<=v<=60 for v in result.values())
    assert result['verified']==6
    return json.dumps(result,sort_keys=True,separators=(',',':')).encode()


def fixture():
    mock={'a'+c:3 for c in 'abcdefghijklmnopqrst'}
    tree=mock
    for name in reversed(SELECT):
        tree={name:tree,'distractor':[{'optimal_inventory':{'invalid':4}},'"}']}

    def ready():
        b=json.dumps(tree,sort_keys=True,separators=(',',':')).encode()
        return b,hashlib.sha256(b).hexdigest()
    raw,h=ready()
    assert extract(raw,h)==tuple(mock)
    ans=json.loads(aggregate(tuple(mock)))
    assert ans['count']==20 and ans['lower']==20 and ans['exceptions']==0
    mock['aa']=False
    for a,x in [(raw,'0'*64),ready()]:
        try:
            extract(a,x)
        except AssertionError:
            continue
        raise AssertionError('guard')
    print('invented scoped extraction and output passed',limits.check())


def run():
    assert Path.cwd()==ROOT
    OUT.mkdir()
    with (OUT/'start.json').open('xb') as f:
        f.write(b'{"started":true}')
    data=(ROOT/'results/E2315/producer_AGREE.json').read_bytes()
    words=extract(data,PIN)
    del data
    result=aggregate(words)
    assert len(result)<1024
    usage=limits.check()
    with (OUT/'verified.json').open('xb') as f:
        f.write(result)
    assert (OUT/'verified.json').read_bytes()==result
    print('verified',usage)


if __name__=='__main__':
    if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode:
        raise SystemExit(2)
    watchdog=limits.start()
    try:
        {'fixture':fixture,'stock':run}[sys.argv[1]]()
    except BaseException:
        print('hold without retry',file=sys.stderr)
        raise SystemExit(1) from None
    finally:
        watchdog.set()
