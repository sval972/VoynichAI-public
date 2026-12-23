"""Irish IDT TRAIN only, local exploratory arithmetic. Aggregate output only."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import comb, prod
from pathlib import Path
import re
import sys
from unicodedata import normalize

TRAIN=Path(__file__).resolve().parents[1]/'data/raw/irish_idt_20261220/ga_idt-ud-train.conllu'
DIGEST='4d3bc888ae5ca154ca13ce2605eb13e0460890f0dd194968042676291e0bcea8'
V=frozenset('aeiouáéíóú')


def norm(w):
    return normalize('NFC',normalize('NFC',w).lower())


def mark(w):
    return int(len(w)>1 and w[0]=='h' and w[1] in V)


def base(w):
    return w[mark(w):]


def barrier(w,misc):
    if any(f!='_' and f!='SpaceAfter=No' and not f.startswith('NamedEntity=')
           for f in misc.split('|')):
        return 'uncertain'
    if any(c in w for c in "'’‘ʼ"):
        return 'apostrophe'
    if any(c in w for c in '-‐‑–—'):
        return 'dash'
    if not w.isalpha():
        return 'number' if any(c.isdigit() for c in w) else 'symbol'
    return ''


@dataclass(frozen=True)
class Edge:
    pos:tuple
    left:str
    right:str
    @property
    def key(self):
        return base(self.left),base(self.right)
    @property
    def h(self):
        return mark(self.right)
    @property
    def end(self):
        return self.left[-1]


def parse(raw):
    assert sha256(raw).hexdigest()==DIGEST
    words={}
    counts=Counter()
    ids=set()
    edges=[]
    for s,block in enumerate(raw.decode().strip('\n').split('\n\n')):
        name,text,*body=block.splitlines()
        assert re.fullmatch('# sent_id = [0-9]+',name) and name not in ids
        ids.add(name)
        assert text.startswith('# text = ') and body
        pieces=[]
        prev=None
        for i,row in enumerate(body,1):
            r=row.split('\t')
            # This release has no ranges or empty IDs. A change is a stop.
            assert len(r)==10 and r[0]==str(i)
            rawform,misc=r[1],r[9]
            w=norm(rawform)
            bad=barrier(w,misc)
            words[s,i]=(r,w,bad)
            counts['tokens.'+(bad or 'word')]+=1
            if i==1:
                counts['initial']+=1
            elif not spaced:
                counts['blocked.no_space']+=1
            elif prev is None:
                counts['blocked.left']+=1
            elif bad:
                counts['blocked.right']+=1
            elif base(w)[0] not in V:
                counts['blocked.other_opening']+=1
            else:
                edges.append(Edge((s,i),prev,w))
            prev=None if bad else w
            spaced='SpaceAfter=No' not in misc.split('|')
            pieces.append(rawform+(' ' if spaced and i<len(body) else ''))
        assert ''.join(pieces)==text[9:]
    assert len(words)==95881 and len(ids)==4005
    assert sum(v for k,v in counts.items() if not k.startswith('tokens.'))+len(edges)==len(words)
    return words,edges,counts


def by(seq,key):
    d=defaultdict(list)
    for x in seq:
        d[key(x)].append(x)
    return dict(d)


def top(counts):
    return min(counts,key=lambda k:(-counts[k],k))


def makecells(edges):
    return by(edges,lambda e:base(e.right))


def shape(row,letters=V):
    n=len(row)
    y=sum(e.end in letters for e in row)
    m=sum(e.h for e in row)
    a=sum(e.h for e in row if e.end in letters)
    return n,y,m,a


def width(n,y,m):
    return min(y,n-y,m,n-m)


def polynomial(margins,g=(1,),work=None):
    for n,y,m in margins:
        if not width(n,y,m):
            continue
        a=max(0,m+y-n)
        p=[comb(y,j)*comb(n-y,m-j) for j in range(a,min(y,m)+1)]
        if work is not None:
            work[0]+=len(g)*len(p)
            assert work[0]<=4000000
        h=[0]*(len(g)+len(p)-1)
        for j,b in enumerate(p):
            for i,c in enumerate(g):
                h[i+j]+=b*c
        g=h
    return g


def power(margins):
    return fractions(polynomial(margins))


def fractions(g):
    z=[v<<j for j,v in enumerate(g)]
    b=[v<<(2*j) for j,v in enumerate(g)]
    s=sum(z)
    x=y=0
    for i in reversed(range(len(z))):
        if 100*(x+z[i])>s:
            break
        x+=z[i]
        y+=b[i]
    return F(x,s),F(y,sum(b))


def scores(rows):
    result={}
    total=Counter()
    for b,row in rows.items():
        m=sum(e.h for e in row)
        part=Counter()
        for e in row:
            part[e.end]+=F(e.h*len(row)-m,len(row))
        total.update(part)
        result[b]=part
    out={}
    for b,row in result.items():
        vals={c:tot-row[c] for c,tot in total.items() if tot>row[c]}
        out[b]=top(vals) if vals else None
    return out


def evaluate(edges,learn):
    cells=makecells(edges)
    choice=scores(cells) if learn else {b:V for b in cells}
    stats=Counter()
    parts=[]
    for b,row in cells.items():
        cue=choice[b]
        if not cue:
            continue
        n,y,m,a=shape(row,cue)
        t=F(a)-F(m*y,n)
        parts.append(t)
        stats['bases']+=1
        stats['slots']+=n
        if 0<y<n:
            stats['both']+=1
            stats['positive' if t>0 else 'negative' if t<0 else 'tie']+=1
        if width(n,y,m):
            stats['variable']+=1
    return stats,sum(parts,F()),max(parts,default=F()),Counter(choice.values())


def describe(edges):
    cells=makecells(edges)
    shapes=list(map(shape,cells.values()))
    marg=[v[:3] for v in shapes]
    flags=Counter()
    for n,y,m,a in shapes:
        flags.update(slots=n,marks=m,cues=y,hits=a,bases=1,matched=int(n>1),
                     variants=int(0<m<n),variable=int(width(n,y,m)>0),
                     active_slots=n if width(n,y,m) else 0,width=width(n,y,m))
    return flags,power(marg)


def mix(choices):
    # Reuse all constant factors once and each variable prefix product.
    work=[0]
    start=polynomial([row[0][0] for row in choices if len(row)==1],work=work)
    groups=sorted((row for row in choices if len(row)>1),
                  key=lambda row:max(width(*s) for s,p in row),reverse=True)
    def descend(j,g):
        if j==len(groups):
            return fractions(g)
        results=[F(),F()]
        for margin,prob in groups[j]:
            for i,v in enumerate(descend(j+1,polynomial([margin],g,work))):
                results[i]+=prob*v
        return results
    return descend(0,start),work[0]


def expected(edges):
    # Conditional on a key, the predecessor cue is fixed, the mark may vary.
    ans=Counter()
    choices=[]
    constant=F()
    for row in makecells(edges).values():
        keys=by(row,lambda e:e.key)
        n=len(keys)
        y=a=0
        offset=0
        g=[1]
        for k,v in keys.items():
            assert all(e.end==k[0][-1] for e in v)
            cue=k[0][-1] in V
            y+=cue
            h=sum(e.h for e in v)
            a+=F(h*cue,len(v))
            if h==len(v):
                offset+=1
            elif h:
                g=[(len(v)-h)*l+h*r for l,r in zip(g+[0],[0]+g)]
        states=[]
        for j,p in enumerate(g):
            prob=F(p,sum(g))
            m=offset+j
            w=width(n,y,m)
            for key,v in dict(slots=n,marks=m,cues=y,hits=a,bases=1,matched=int(n>1),
                              variants=int(0<m<n),variable=int(w>0),
                              active_slots=n if w else 0,width=w).items():
                ans[key]+=prob*v
            constant+=prob*(a-F(m*y,n))
            states.append(((n,y,m),prob))
        if any(width(*x) for x,p in states):
            choices.append(states)
    count=prod(map(len,choices))
    print('one', {k:round(float(v),6) for k,v in ans.items()},'excess',float(constant),'states',count)
    if count<=10000:
        totals,cost=mix(choices)
        print('mean size/power',*[float(t) for t in totals],'products',cost)
        return ans,totals
    return ans,None


def diagnose(edges):
    cnt=by(edges,lambda e:e.key)
    print('distinct, repeated, mixed keys',len(cnt),sum(len(z)>1 for z in cnt.values()),
          sum(0<sum(e.h for e in z)<len(z) for z in cnt.values()))
    expected(edges)
    for label,roster in [('all',edges),('unique',[e for e in edges if len(cnt[e.key])==1])]:
        flags,ab=describe(roster)
        print(label,dict(flags),'size/power',*[float(v) for v in ab])
        rows=makecells(roster)
        q=top(Counter(base(e.right) for e in roster))
        r=top(Counter(e.left for e in roster))
        print('dominant right, left frequency',len(rows[q]),sum(e.left==r for e in roster))
        print('pair count,marks,centered',sorted([
            (len(v),sum(e.h for e in v),float(sum(e.h for e in v)-
             F(len(v)*sum(e.h for e in rows[k[1]]),len(rows[k[1]]))) if k[0][-1] in V else 0)
            for k,v in by(roster,lambda e:e.key).items()],key=lambda a:-a[2])[:4])
        for mode,sub in [('full',roster),('omit B',[e for e in roster if base(e.right)!=q]),
                         ('omit L',[e for e in roster if e.left!=r]),
                         ('bare L',[e for e in roster if base(e.left)!=base(r)]),
                         ('either L',[e for e in roster if base(r) not in e.key])]:
            for learn in (False,True):
                st,s,l,c=evaluate(sub,learn)
                print(mode,'learn' if learn else 'vowel',
                      *[st[k] for k in 'slots bases both variable positive negative tie'.split()],
                      round(float(s),6),round(float(l),6),repr(c) if learn and mode=='full' else '')


if __name__=='__main__':
    assert __debug__ and sys.argv[1:]==['train']
    words,edges,counts=parse(TRAIN.read_bytes())
    print(dict(counts))
    diagnose(edges)
