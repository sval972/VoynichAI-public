"""Fake transport. Every byte generated in memory. No source selector."""
from hashlib import sha1
from fractions import Fraction as F
from itertools import product
from math import comb
import pair

SECRET = 'decoy } " ['
SCALE = {
    'ZL': (('0.040048362','0.999914653','0.999626376','0.048933504',
            '0.580969192','0.944782595'),True,'overlap'),
    'IT': (('0.049383039','1.000000000','1.000000000','0.045838811',
            '0.993950907','0.999999148'),True,'overlap')}
DENY = (b'DENY',)


def factors(name):
    a,b,g,m,n,s,r,K = ((22,72,43,16,420,94,15,148) if name=='ZL'
                        else (253,20,45,26,1598,273,40,532))
    other = int(name=='ZL')
    rest = [6]*(a-r)+[4]*(b-other)
    groups = [[6]*r+[4]*other]+[rest[j::m-1] for j in range(m-1)]
    groups += [[] for i in range(g-m)]
    panels = []
    for i,group in enumerate(groups):
        p = [1]
        for width in group:
            q = [comb(width//2,k)**2 for k in range(width//2+1)]
            nxt = [0]*(len(p)+len(q)-1)
            for j,h in product(range(len(p)),range(len(q))):
                nxt[j+h] += p[j]*q[h]
            p = nxt
        panels.append((i%7,p))
    return panels,K


def make(big=False):
    sizes = dict(train=47,validation=28,test=26) if big else dict(train=4,validation=1,test=1)
    split = {tag+str(i):dict(split=tag,unread=SECRET) for tag,v in sizes.items() for i in range(v)}
    cfg,spec = [],{}
    for view in ('ZL_EVA','ZL_STA','IT_EVA','IT_STA'):
        if view.endswith('STA'):
            cfg.append(dict(configuration=view,by_group={SECRET:SECRET}))
            continue
        z = view.startswith('ZL')
        if big:
            panels,k = factors(view[:2])
            stats = (43,16,5000,3932,420,94,95) if z else (45,26,12676,8787,1598,273,241)
        else:
            panels,k = [(1,[1,2,1]),(0,[1,1]),(2,[3])],1
            stats = (3,2,12,6,6,3,4)
        expected = sum(F(o)+F(len(p)-1,2) for o,p in panels)
        total = sum(o for o,p in panels)+k
        signs = [0,0,0]
        by = {}
        for i,(o,p) in enumerate(panels):
            j = min(k,len(p)-1)
            k -= j
            if len(p)>1:
                signs[0 if 2*j>len(p)-1 else 1 if 2*j<len(p)-1 else 2] += 1
            by['train'+str(i)] = dict(observed=o+j,skip=SECRET,distribution=dict(
                offset=o,weights=list(map(str,p)),denominator=str(sum(p))))
        assert k==0
        spec[view] = (*stats,total,str(expected),tuple(signs))
        cfg.append(dict(configuration=view,by_group=by,other=SECRET))
    ref = SCALE if big else {k:(('0.000000000',)*6,False,'gap') for k in ('IT','ZL')}
    return [split,dict(configurations=cfg)],spec,sizes,ref


def transport(items,big=False,corrupt=''):
    raw = [pair.canonical(x) for x in items]
    if big:
        assert all(len(x)<=n for x,n in zip(raw,(14777,500579)))
        raw = [x.ljust(n) for x,n in zip(raw,(14777,500579))]
    if corrupt=='duplicate':
        raw[1] = raw[1].replace(b'"observed":',b'"observed":0,"observed":',1)
    refs = tuple(('fake'+str(i),'fakefile'+str(i),len(x),sha1(b'blob %d\0'%len(x)+x).hexdigest())
                 for i,x in enumerate(raw))
    calls = []
    def read(args,cap):
        i = len(calls)
        calls.append(args)
        if i<4:
            commit,path,n,digest = refs[i//2]
            assert args==('ls-tree','-z','-l',commit if i%2==0 else 'HEAD','--',path)
            if corrupt=='tree' and i==3:
                return b'wrong'
            return f'100644 blob {digest} {n}\t{path}\0'.encode()
        _,_,n,digest = refs[i-4]
        assert args==('cat-file','blob',digest) and cap==n
        if corrupt=='late' and i==5:
            raise OSError
        return raw[i-4] if corrupt!='digest' else b'x'*n
    return refs,read,calls


def play(big=False,fixture=None,corrupt=''):
    items,spec,sizes,ref = make(big) if fixture is None else fixture
    refs,read,calls = transport(items,big,corrupt)
    out = pair.run(read,refs,spec,sizes,DENY,ref)
    assert len(calls)==6 and SECRET.encode() not in out
    return out
