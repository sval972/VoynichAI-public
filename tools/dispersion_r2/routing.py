"""Distribution only. No binding, import of the observation reader or Git access."""
from fractions import Fraction as F
from hashlib import sha1
from math import gcd
import re
from framing import require,fields as envelope,leaf,root
import mass

def fields(*args):
    out = envelope(*args)
    require(len(out)<128)
    return out


def train(data,sizes,deny):
    counts = dict.fromkeys(sizes,0)
    ids = set()
    for name,item in fields(data,root(data)).items():
        label = leaf(data,fields(data,item)[b'split'])
        counts[label] += 1
        if label=='train':
            require(name not in deny)
            ids.add(name)
    require(counts==sizes)
    return ids


def packets(read,objects):
    require(len(objects)==2)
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
        g,m,all_n,all_s,n,s,max_n,K,mean,signs = spec[v]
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
        reduced,k = [mass.factor(p,(1,)) for _,p in panels if len(p)>1],K-start
        joint = mass.poly(reduced)
        require(len(joint)==width+1 and sum(joint)==primitive and joint[k]>0)
        require(sum(j*x for j,x in enumerate(joint))==(expectation-start)*primitive)
        frames[v[:2]] = (panels,K)
    return frames
