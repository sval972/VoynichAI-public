"""Bounded projection and comparator. No paths, credentials or fetch capability."""
from fractions import Fraction as F
from hashlib import sha1
from math import gcd
import json
import re
from framing import require,root,fields,leaf,train
import producer
import auditor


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
        sign = [0,0,0]
        for item in by.values():
            group = fields(data,item)
            observed = leaf(data,group[b'observed'])
            parts = fields(data,group[b'distribution'])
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
            require(type(observed) is int and offset<=observed<offset+len(row))
            if len(row)>1:
                diff = (observed-offset)*den-sum(i*t for i,t in enumerate(row))
                sign[0 if diff>0 else 1 if diff<0 else 2] += 1
            panels.append((offset,row,observed))
        require(tuple(sign)==tuple(signs) and sum(x for o,p,x in panels)==K)
        require(sum(len(p)>1 for o,p,x in panels)==m and s<=width<=n//2)
        require(start<=K<=start+width<=all_n)
        require(abs(expectation-F(mean))<=F(1,2000000))
        k = K-start
        joint = (1,)
        for off,p,obs in panels:
            d = gcd(*p)
            temp = [0]*(len(joint)+len(p)-1)
            for i,t in enumerate(joint):
                for j,w in enumerate(p):
                    temp[i+j] += t*(w//d)
            joint = tuple(temp)
        require(len(joint)==width+1 and sum(joint)==primitive and joint[k]>0)
        require(sum(j*x for j,x in enumerate(joint))==(expectation-start)*primitive)
        frames[v[:2]] = (tuple(panels),K)
    return frames



def fmt(x):
    n = round(x*10**9)
    return str(n//10**9)+'.'+str(n%10**9).zfill(9)


def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def controls(laws):
    common,wide,mod = laws
    for law in laws:
        require(law.keys()==common.keys() and min(law.values())>0 and sum(law.values())==1)
    # Cumulative inclusive probabilities. Validate rounded powers only after exact tests.
    def region(law,reverse):
        seen = F()
        keep = set()
        for j in sorted(law,reverse=reverse):
            seen += law[j]
            if 20*seen>1:
                break
            keep.add(j)
        return keep
    upper,lower = region(common,True),region(wide,False)
    rates = tuple(sum((law[j] for j in region),F()) for law in laws for region in (upper,lower))
    require(rates[0]<=F(1,20) and rates[3]<=F(1,20))
    shape = 'overlap' if upper & lower else 'gap' if common.keys()-(upper|lower) else 'partition'
    return tuple(map(fmt,rates)),min(rates[1:3])>=F(4,5),shape


def compare(first,second,reference):
    require(first==second)
    marginal,laws,j,tails,flags = first
    require(type(j) is int and 0<=j<=16*len(marginal))
    require(controls(laws)==reference)
    for law in laws:
        require(j in law)
    expected = (1-sum(p for i,p in laws[0].items() if i<j),
                1-sum(p for i,p in laws[1].items() if i>j))
    require(tails==expected and flags==tuple(x<=F(1,20) for x in expected))
    return dict(J=j,upper=fmt(tails[0]),lower=fmt(tails[1]),
                reject_common=flags[0],reject_wide=flags[1])


def shared(rows):
    return {law:all(r['reject_'+law] for r in rows.values()) for law in ('common','wide')}


def release(raw,limits):
    out = json.loads(raw)
    require(canonical(out)==raw and set(out)=={'IT','ZL','shared'})
    rows = {k:out[k] for k in ('IT','ZL')}
    require(canonical(out['shared'])==canonical(shared(rows)))
    for key,r in rows.items():
        m,shape = limits[key]
        require(set(r)=={'J','upper','lower','reject_common','reject_wide'})
        require(type(r['J']) is int and 0<=r['J']<=16*m)
        for name,decision in [('upper','reject_common'),('lower','reject_wide')]:
            p,flag = r[name],r[decision]
            require(type(flag) is bool and type(p) is str and re.fullmatch(r'0\.[0-9]{9}|1\.000000000',p))
            require(F(p)==F(1,20) or flag==(F(p)<F(1,20)))
        count = int(r['reject_common'])+int(r['reject_wide'])
        require(count in {'overlap':(1,2),'gap':(0,1),'partition':(1,)}[shape])
    return raw


def run(read,bindings,spec,sizes,deny,reference):
    require(__debug__)
    blobs = iter(packets(read,bindings))
    allowed = train(next(blobs),sizes,deny)
    frames = extract(next(blobs),allowed,spec)
    require(next(blobs,None) is None and set(frames)==set(reference)=={'IT','ZL'})
    results = {}
    limits = {}
    for key,(panels,total) in frames.items():
        # Immutable tuple input. No result, callable or mutable state passed between calculators.
        first = producer.produce(panels,total)
        second = auditor.audit(panels,total)
        results[key] = compare(first,second,reference[key])
        limits[key] = spec[key+'_EVA'][1],reference[key][2]
        del first,second
    return release(canonical(dict(results,shared=shared(results))),limits)
