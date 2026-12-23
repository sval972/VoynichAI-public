"""Future calculation of conditional operating characteristics only."""
from fractions import Fraction as F
from hashlib import sha1
from math import gcd
import json
import re

import core
from core import require
from framing import root, fields, leaf, train, SPLIT


OBJECTS = (
    ("4205e51713b21d41f8cbc8839e5be28c97598ce7","data/metadata/folio_split.json",
     14777,"72d7967b47d3924bed7f1a48cb98d5ea25362931"),
    ("862cf9be536f979e6995251a20d940c103a06724","results/E1109/v1/summary.json",
     500579,"b8770614bba299721af97e763d01fa9bd40cc44a"),
)
# Total and variable group counts, total slots/strata, variable slots/strata,
# maximum variable slots from rounded share, externally fixed K and uniform mean.
SPEC = {"ZL_EVA":(43,16,5000,3932,420,94,95,728,"685.159295"),
        "IT_EVA":(45,26,12676,8787,1598,273,241,1600,"1467.221130")}
LABELS = ('size_common','power_against_common','power_against_wide',
          'size_wide','moderate_reject_common','moderate_reject_wide')


def packets(read,objects=OBJECTS):
    for rev,path,n,oid in objects:
        for ref in (rev,'HEAD'):
            line = read(('ls-tree','-z','-l',ref,'--',path),512)
            meta,name = line.split(b'\t')
            require(name==path.encode()+b'\0' and
                    meta.split()==[b'100644',b'blob',oid.encode(),str(n).encode()])
    for rev,path,n,oid in objects:
        raw = read(('cat-file','blob',oid),n)
        require(len(raw)==n<=524288 and sha1(b'blob %d\0'%n+raw).hexdigest()==oid)
        yield raw


def positive(raw):
    require(type(raw) is str and re.fullmatch(r'[1-9][0-9]{0,1299}',raw))
    return int(raw)


def extract(data,ids,spec):
    configs = fields(data,fields(data,root(data))[b'configurations'],True)
    require(len(configs)==4)
    frames = {}
    for i,v in enumerate(('ZL_EVA','ZL_STA','IT_EVA','IT_STA')):
        cfg = fields(data,configs[i])
        require(leaf(data,cfg[b'configuration'])==v)
        if v.endswith('_STA'):
            continue
        g,m,all_n,all_s,n,s,max_n,K,mean = spec[v]
        by = fields(data,cfg[b'by_group'])
        require(len(by)==g and by.keys()<=ids)
        width = start = 0
        denom = primitive = 1
        expectation = F()
        panels = []
        for item in by.values():
            parts = fields(data,fields(data,item)[b'distribution'])
            require(set(parts)=={b'offset',b'weights',b'denominator'})
            offset = leaf(data,parts[b'offset'])
            require(type(offset) is int and 0<=offset<=all_n)
            ww = fields(data,parts[b'weights'],True)
            require(1<=len(ww)<=1+max_n//2)
            row = tuple(positive(leaf(data,x)) for x in ww.values())
            den = positive(leaf(data,parts[b'denominator']))
            require(sum(row)==den)
            require(all(b*b>=a*c for a,b,c in zip(row,row[1:],row[2:])))
            denom *= den
            primitive *= den//gcd(*row)
            require(denom<=1<<(all_n-all_s) and primitive<=1<<(n-s))
            expectation += offset+F(sum(j*x for j,x in enumerate(row)),den)
            width += len(row)-1
            start += offset
            panels.append((offset,row))
        require(sum(len(p)>1 for o,p in panels)==m and s<=width<=n//2)
        require(start<=K<=start+width<=all_n)
        require(abs(expectation-F(mean))<=F(1,2000000))
        reduced,k = core.normalize(panels,K)
        joint = core.single.polynomial(reduced)
        require(len(joint)==width+1 and sum(joint)==primitive and joint[k]>0)
        require(sum(j*x for j,x in enumerate(joint))==(expectation-start)*primitive)
        frames[v[:2]] = (panels,K)
    return frames


def fmt(x):
    c = round(x*10**9)
    return str(c//10**9)+'.'+str(c%10**9).zfill(9)


def compute(blobs,spec=SPEC,sizes=SPLIT):
    allowed = train(next(blobs),sizes)
    frames = extract(next(blobs),allowed,spec)
    require(next(blobs,None) is None)
    out = {}
    for name,(panels,total) in frames.items():
        tables = core.calculate(panels,total)[2]
        out[name] = dict(zip(LABELS,map(fmt,core.six(tables)),strict=True))
        out[name]['feasible'] = core.passed(tables)
    return out


def filter_result(data):
    result = json.loads(data)
    require(set(result)=={'ZL','IT'} and
            json.dumps(result,sort_keys=True,separators=(',',':')).encode()==data)
    for row in result.values():
        require(set(row)==set(LABELS)|{'feasible'} and type(row['feasible']) is bool)
        for label in LABELS:
            x = row[label]
            require(re.fullmatch(r'(?:0\.[0-9]{9}|1\.000000000)',x))
            if label.startswith('size_'):
                require(F(x)<=F(1,20))
        p = min(F(row[k]) for k in LABELS[1:3])
        if p!=F(4,5):
            require(row['feasible']==(p>F(4,5)))
    return data
