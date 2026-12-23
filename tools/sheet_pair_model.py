"""E2412 conditional models. No file access. Inputs are one witness at a time."""
from collections import Counter,defaultdict
from dataclasses import dataclass
from hashlib import sha256
from math import log2,exp2,fsum
from random import Random
from string import ascii_lowercase

ABC=ascii_lowercase.replace('w','')
NEG=float('-inf')
NAMES=('spelling','token','layout','position','last','edge','joint','page',
       'same','interrupted','recent','near','additional')
STEPS=32


def require(ok):
    if not ok:
        raise ValueError('invalid forecast design')


def plus(a,b):
    if a==NEG:
        return b
    if b==NEG:
        return a
    if a<b:
        a,b=b,a
    return a+log2(1+exp2(b-a))


def edge(x):
    return x[0],x[-1],len(x)


def one(x,y):
    if len(x)==len(y):
        return sum(u!=v for u,v in zip(x,y))==1
    if len(x)>len(y):
        x,y=y,x
    if len(y)!=len(x)+1:
        return False
    i=next((j for j,z in enumerate(x) if z!=y[j]),len(x))
    return x[i:]==y[i+1:]


def degree(x,size):
    n=len(x)
    deletion=0 if n==1 else 1+sum(u!=v for u,v in zip(x,x[1:]))
    return deletion+n*(size-1)+(n+1)*size-n


def location(line,i):
    # i is the zero-based predecessor slot, regardless of omitted earlier slots.
    return line.hand,line.section,min(i,4)


@dataclass(frozen=True)
class Prefix:
    page:str
    line:str
    slot:int
    place:tuple
    last:str
    before:object
    recent:tuple
    seen:Counter

def catalog(rows,arm,alphabet=ABC):
    require(arm in ('strict','local') and len({x.w for x in rows})==1)
    require(len({(x.page,x.order) for x in rows})==len(rows))
    sheets={}
    pages={}
    for x in sorted(rows,key=lambda r:(r.page,r.order)):
        require(sheets.setdefault(x.sheet,x.fold)==x.fold)
        require(pages.setdefault(x.page,x.sheet)==x.sheet)
        ids=set(x.ids(arm))
        for i,t in enumerate(x.slots):
            if i in ids:
                require(t and all(c in alphabet for c in t))
        yield x,ids


def stream(rows,arm,alphabet=ABC):
    # Generate the prediction context BEFORE examining the successor's spelling.
    page=None
    for row,ids in catalog(rows,arm,alphabet):
        if row.page!=page:
            page=row.page
            seen=Counter()
        run=[]
        for i,x in enumerate(row.slots):
            if i not in ids:
                run.clear()
                continue
            if run:
                key=Prefix(page,row.loc,i-1,location(row,i-1),run[-1],
                           run[-2] if len(run)>1 else None,tuple(run[-8:]),seen.copy())
                yield key,x,row
            seen[x]+=1
            run.append(x)


def rearrange(design):
    # Input consists of fitting-side contexts ONLY. Independent of successor labels.
    groups=defaultdict(list)
    for i,(place,x,parity) in enumerate(design):
        # Adjacent events overlap. The answer at i cannot donate to i's pool.
        groups[place,edge(x),parity].append(i)
    alt=[x for place,x,parity in design]
    movable=changed=0
    for key,ix in groups.items():
        pool=[alt[i] for i in ix]
        if len(set(pool))>1:
            movable+=len(ix)
            seed=sha256(('pair-null-1/'+repr(key)).encode()).digest()
            Random(seed).shuffle(pool)
            for i,x in zip(ix,pool):
                changed+=int(alt[i]!=x)
                alt[i]=x
    return alt,(len(design),movable,changed)


class Law:
    def __init__(self,rows,arm,alphabet=ABC):
        self.alphabet=alphabet
        require(len(set(alphabet))==len(alphabet)>1)
        self.sheets={r.sheet for r in rows}
        self.pages={r.page for r in rows}
        self.views={r.w for r in rows}
        self.letters=defaultdict(Counter)
        self.tables=[defaultdict(Counter) for _ in range(8)]
        keys=[]
        outcomes=[]
        for row,ids in catalog(rows,arm,alphabet):
            for j in sorted(ids):
                y=row.slots[j]
                require(all(c in alphabet for c in y))
                self.tables[0][None][y]+=1
                for a,b in zip('^'+y,y+'$'):
                    self.letters[a][b]+=1
                if j-1 in ids:
                    keys.append((location(row,j-1),row.slots[j-1],(j-1)%2))
                    outcomes.append(y)
        alt,self.shifts=rearrange(keys)
        for ((place,x,_),other,y) in zip(keys,alt,outcomes,strict=True):
            for table,k in zip(self.tables[1:],self.keys(place,x,other),strict=True):
                table[k][y]+=1
        self.sizes=[{k:v.total() for k,v in tab.items()} for tab in self.tables]

    @staticmethod
    def keys(place,x,other):
        return (place[:2],place[2],x[-1],edge(x),(place,edge(x)),x,other)

    def spell(self,y):
        # First sign compulsory. Every later step has a positive stopping chance.
        total=0.
        for a,b in zip('^'+y,y+'$'):
            counts=self.letters.get(a,{})
            total+=log2((counts.get(b,0)+1)/(sum(counts.values())+len(self.alphabet)+(a!='^')))
        return total

    def smooth(self,i,key,y,back,mass):
        n=self.sizes[i].get(key,0)
        if not n:
            return back
        count=self.tables[i][key].get(y,0)
        return plus(log2(count) if count else NEG,log2(mass)+back)-log2(n+mass)

    def parts(self,c,y):
        require(y and all(z in self.alphabet for z in y))
        q=self.spell(y)
        unigram=self.smooth(0,None,y,q,max(1,len(self.tables[0].get(None,{}))))
        x=c.last
        h,pos,end,e,j,lex,null=self.keys(c.place,x,x)
        layout=self.smooth(1,h,y,unigram,128)
        order=self.smooth(2,pos,y,unigram,128)
        last=self.smooth(3,end,y,unigram,128)
        rim=self.smooth(4,e,y,last,32)
        joint=self.smooth(5,j,y,rim,16)
        page=log2(c.seen[y]/c.seen.total()) if c.seen[y] else NEG
        same=0. if y==x else NEG
        delayed=(0. if c.before==y else NEG) if c.before not in (None,x) else unigram
        recent=log2(c.recent.count(y)/len(c.recent)) if y in c.recent else NEG
        near=fsum(1/degree(t,len(self.alphabet)) for t in c.recent if one(t,y))/len(c.recent)
        return (q,unigram,layout,order,last,rim,joint,page,same,delayed,recent,
                log2(near) if near else NEG,self.smooth(6,lex,y,rim,32),self.smooth(7,null,y,rim,32))


def relative(parts):
    top=max(parts)
    return tuple(exp2(p-top) for p in parts)


def em(obs):
    # Identical unit pseudo-count per component and iteration budget in every arm.
    # Fit baseline once per view and fold, then compare two 13-component extensions.
    require(len(obs)>0)
    k=len(obs[0])
    w=[1/k]*k
    for _ in range(STEPS):
        hits=[1.]*k
        for row in obs:
            terms=[a*b for a,b in zip(w,row,strict=True)]
            den=sum(terms)
            for i,num in enumerate(terms):
                hits[i]+=num/den
        w=[x/(len(obs)+k) for x in hits]
    return tuple(w)


def choose(part,arm):
    if arm=='base':
        return part[:-2]
    require(arm in ('added','disrupted'))
    return part[:-2]+(part[-2 if arm=='added' else -1],)


def fit(rows,arm,alphabet=ABC):
    bins=sorted({r.fold for r in rows})
    require(len(bins)>=2)
    parts=[]
    for f in bins:
        inner=[r for r in rows if r.fold!=f]
        law=Law(inner,arm,alphabet)
        for c,y,r in stream([r for r in rows if r.fold==f],arm,alphabet):
            require(r.sheet not in law.sheets and r.page not in law.pages)
            parts.append(law.parts(c,y))
    weights={k:em([relative(choose(v,k)) for v in parts]) for k in ('base','added','disrupted')}
    return Law(rows,arm,alphabet),weights


def mix(parts,weights):
    top=max(parts)
    return top+log2(fsum(w*exp2(p-top) for w,p in zip(weights,parts,strict=True)))


def predict(model,c,y):
    law,weights=model
    parts=law.parts(c,y)
    return {k:mix(choose(parts,k),w) for k,w in weights.items()}


def forecast(rows,arm,alphabet=ABC):
    # Returns no forecast for an in-sample page, even if two sides are mislabeled.
    for f in sorted({r.fold for r in rows}):
        model=fit([r for r in rows if r.fold!=f],arm,alphabet)
        law,_=model
        for c,y,r in stream([r for r in rows if r.fold==f],arm,alphabet):
            require(r.sheet not in law.sheets and r.page not in law.pages and r.w in law.views)
            yield model,c,y,r,predict(model,c,y)
