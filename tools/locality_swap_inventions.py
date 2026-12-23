"""Synthetic checks of locality selection and randomization. No native inputs or imports."""
from collections import Counter
from fractions import Fraction as F
from itertools import product, combinations
from math import comb, lcm, prod, sqrt, log
import re


def masked(word):
    if len(re.findall("ch|sh",word))!=1 or not re.search("[cs]h[eo]",word):
        return None
    return re.sub("([cs])h[eo]",r"\1@",word)


def related(x,y):
    if len(x)==len(y):
        return sum(a!=b for a,b in zip(x,y))<=1
    if len(x)>len(y):
        x,y=y,x
    return any(x==y[:i]+y[i+1:] for i in range(len(y)))


def greedy(sites):
    # Independent direct components and sorted greedy rule for one invented page.
    rows = sorted((p,i,j,role,masked(word)) for p,i,j,role,word in sites if masked(word))
    assert len({(i,j) for _,i,j,_,_ in rows}) == len(rows)
    forms = {s:re.sub("[cs]@","@",s) for *_,s in rows}
    fam = {s:s for s in forms}
    for x,y in combinations(forms,2):
        if related(forms[x],forms[y]):
            source,dest = fam[x],fam[y]
            fam = {s:dest if f==source else f for s,f in fam.items()}
    active = {p for p,*_ in rows if len({fam[s] for q,_,_,_,s in rows if q==p})>=2}
    pool = [r for r in rows if r[0] in active]
    used=set()
    out=[]
    for t in pool:
        if t in used:
            continue
        for a in pool:
            if a in used or t[0]!=a[0] or t[1]==a[1] or fam[t[-1]]==fam[a[-1]]:
                continue
            b=next((r for r in pool if r not in used and r[0]!=t[0] and r[3:]==a[3:]),None)
            if b:
                out.append(tuple((r[1],r[2]) for r in (t,a,b)))
                used.update((t,a,b))
                break
    return tuple(out)


def symmetric(sites):
    # Abstract template/family IDs, fully marked adjacent paragraphs in the fixtures.
    # Row = paragraph, line, slot, role, template, family.
    out=[]
    for t,a,b in product(sites,repeat=3):
        if (t[0]==a[0]!=b[0] and a[1]!=t[1] and t[5]!=a[5] and a[3:]==b[3:]
                and a[1]+b[1]==2*t[1]):
            out.append((1 if a[1]<t[1] else -1,frozenset((r[1],r[2]) for r in (t,a,b))))
    return out


def capacity(candidates):
    # Tiny set-packing oracle. Number per orientation possible with no token reuse.
    return max(min(sum(d==1 for d,_ in z),sum(d==-1 for d,_ in z))
               for m in range(len(candidates)+1) for z in combinations(candidates,m)
               if len(set().union(*(s for d,s in z)))==3*m)


def gain(t,a,b):
    return int(t==a)-int(t==b)


def score(sheets):
    return sum(F(sum(gain(*t) for t in sh),len(sh)) for sh in sheets)/len(sheets)


def permutation(sheets):
    # Keep ties in the denominator of each sheet.
    dist = Counter({F(0):1})
    for sh in sheets:
        m = sum(a!=b for t,a,b in sh)
        new = Counter()
        for w in range(m+1):
            for x,c in dist.items():
                new[x+F(2*w-m,len(sh)*len(sheets))] += c*comb(m,w)
        dist=new
    return {x:F(n,dist.total()) for x,n in dist.items()}


def direct(sheets):
    dist = Counter()
    for signs in product((0,1),repeat=sum(map(len,sheets))):
        swap = iter(signs)
        obs = [[(t,b,a) if next(swap) else (t,a,b) for t,a,b in sh] for sh in sheets]
        dist[score(obs)] += 1
    return {x:F(n,dist.total()) for x,n in dist.items()}


def check():
    # Two training templates and two other target families. Include an earlier
    # distractor of a different role. Every designated flip must preserve the result.
    spec=[(1,2,2,0,"aaaach"), (1,3,1,0,"rrrrsh"), (1,4,1,0,"ddddch"),
          (1,5,1,0,"llllch"), (7,7,1,1,"rrrrsh"), (7,8,1,0,"rrrrsh"),(7,9,2,0,"llllch")]
    found=set()
    for bits in product("eo",repeat=len(spec)):
        found.add(greedy([(*site,s+v) for (*site,s),v in zip(spec,bits)]))
    assert found=={(((2,2),(3,1),(8,1)),((4,1),(5,1),(9,2)))}
    assert masked("che") == masked("cho") and masked("che")!=masked("she")
    assert masked("chesh") is None and masked("cha") is None
    # Changing a nonfocal mark or the boundaries is outside the transformation.
    assert masked("chea")!=masked("chee")
    assert related("@aa","@ab") and related("@ab","@bb") and not related("@aa","@bb")

    rows=[(int(i>8),i,2,0,k,k) for i,k in [(3,1),(7,3),(11,1),(6,2),(10,4),(14,2)]]
    pairs=symmetric(rows)
    assert len(pairs)==2 and capacity(pairs)==1
    assert capacity(symmetric(rows[:-1]))==0
    # Each orientation exists separately. They compete for one donor site.
    contested = [(int(i>8),i,2,0,k,k) for i,k in [(3,1),(7,3),(11,1),(9,4),(15,1)]]
    conflict=symmetric(contested)
    assert {d for d,_ in conflict}=={-1,1} and capacity(conflict)==0

    for t,a,b in product((0,1),repeat=3):
        assert gain(t,a,b)==(2*t-1)*(a-b)
    for panel in product(product((0,1),repeat=3),repeat=3):
        sheets = [panel[:1],panel[1:]]
        dist = permutation(sheets)
        assert dist==direct(sheets)
        # Inclusive upper tail is super-uniform on the actual finite orbit.
        for x in dist:
            tail=sum(v for k,v in dist.items() if k>=x)
            assert sum(v for k,v in dist.items() if sum(p for s,p in dist.items() if s>=k)<=tail)<=tail
    yes,no,tie=(1,1,0),(1,0,1),(0,0,0)
    assert score([[yes],[no,no,tie]])==F(1,6)
    assert permutation([[tie]])=={0:1}
    # Conditioning on fixed template count AND unordered pair sums leaves a uniform orbit.
    # Six donor tokens, paired in order. T fixed. No assumption of iid tokens.
    groups={}
    for ones in combinations(range(6),3):
        donors=[int(j in ones) for j in range(6)]
        sums=tuple(sum(donors[j:j+2]) for j in (0,2,4))
        triples=[(t,*donors[j:j+2]) for j,t in zip((0,2,4),(1,0,1))]
        sh=[triples[:1],triples[1:]]
        reference,hist=groups.setdefault(sums,(permutation(sh),Counter()))
        hist[score(sh)]+=1
    for reference,hist in groups.values():
        assert reference=={x:F(n,hist.total()) for x,n in hist.items()}
    # Each pair marginally fair but a single orientation bit controls all six.
    fake = permutation([[yes]*6])
    assert fake[1]==F(1,64) and F(1,2)>fake[1]
    # All outcomes marginally fair within each pair, but conditioning on the target
    # can fix the direction. Separate from dependence between pairs.
    assert all(gain(t,t,1-t)==1 for t in (0,1))
    # On an orbit of two exchangeable sites, answer-dependent choice always wins.
    assert all(gain(1,max(a,b),min(a,b))==1 for a,b in ((0,1),(1,0)))


def mechanisms():
    # Independent emissions at each of the three positions.
    def expected(x,y,z):
        value=sum(gain(*b)*prod(p if u else 1-p for p,u in zip((x,y,z),b))
                  for b in product((0,1),repeat=3))
        assert value==(2*x-1)*(y-z)
        return value
    assert expected(F(2,5),F(3,5),F(3,5))==0
    assert sum(expected(x,x,y) for x,y in product((F(4,25),F(17,25)),repeat=2))/4==F(169,1250)
    # Boundary after row 8. All six rows are interior, both orientations at distance 4.
    for t,a,b in ((7,3,11),(10,14,6)):
        assert expected(*(F(3+2*i,40) for i in (t,a,b)))==F(3,50)
        assert expected(*(F(1,5) if i<=8 else F(4,5) for i in (t,a,b)))==F(9,25)
    # Symmetric stationary copying of last bit with probability 3/4, fresh fair otherwise.
    # One step persistence is 7/8. Enumerate the complete chain including all ties.
    for da,db in ((1,3),(2,2)):
        value=F(0)
        for path in product((0,1),repeat=da+db+1):
            prob=F(1,2)*prod(F(7 if a==b else 1,8) for a,b in zip(path,path[1:]))
            value+=gain(path[da],path[0],path[-1])*prob
        assert value==(F(3,4)**da-F(3,4)**db)/2
    # Equal row distances, identical matched role and donor template, no language.
    # A repeating eight-row block of zeros then eight ones, without using paragraph flags.
    schedule = {i:((i-1)//8)%2 for i in range(1,33)}
    for t,a,b in ((7,3,11),(10,14,6)):
        assert gain(*(schedule[i] for i in (t,a,b)))==1
        # Interior slot 2 vs 3 alone. If slots also match the effect disappears.
        assert gain(*(j%2 for j in (2,2,3)))==1 and gain(*(j%2 for j in (2,2,2)))==0
    # A stationary chain measured in words: equal distances in rows need not
    # be equal in tokens. Equal role alone cannot change a donor marginal.
    assert (F(3,4)**8-F(3,4)**16)/2>0
    assert expected(F(3,4),F(4,5),F(4,5))==0
    assert gain(0,0,0)==0


def power_example(N,S):
    # Nearly even sheet sizes and all discordant. Exact integer mass at fixed common p.
    a,r=divmod(N,S)
    sizes=[(a,S-r),(a+1,r)]
    den=lcm(a,a+1)*S
    classes=Counter()
    for i,j in product(range(a*(S-r)+1),range((a+1)*r+1)):
        x=(2*i-a*(S-r))*(a+1)+(2*j-(a+1)*r)*a
        classes[x,i+j]+=comb(a*(S-r),i)*comb((a+1)*r,j)
    null=Counter()
    for (x,k),v in classes.items():
        null[x]+=v
    assert null.total()==2**N and all(null[x]==null[-x] for x in null)
    tail=0
    for x in sorted(null,reverse=True):
        if 20*(tail+null[x])>2**N:
            break
        tail+=null[x]
        cutoff=x
    def coefficients(test):
        out=Counter()
        for (x,k),v in classes.items():
            if test(x):out[k]+=v
        return out
    positive=coefficients(lambda x:x>=cutoff)
    nonpositive=coefficients(lambda x:x<=0)
    def mass(coef,p):
        i,j=p.numerator,p.denominator-p.numerator
        return F(sum(v*i**k*j**(N-k) for k,v in coef.items()),p.denominator**N)
    assert mass(positive,F(1,2))==F(tail,2**N)
    def threshold(test):
        # First effect in 1/10000 increments reaching the criterion.
        lo,hi=0,10000
        while lo<hi:
            mid=(lo+hi)//2
            if test(F(10000+mid,20000)):hi=mid
            else:lo=mid+1
        return lo/10000
    V=sum(F(count,n) for n,count in sizes)/S**2
    # Cross-check the mass by ordinary enumeration on a smaller weighted panel.
    if N<=10:
        equal=[[(1,1,0)]*n for n,c in sizes for _ in range(c)]
        assert {F(x,den):F(v,2**N) for x,v in null.items()}==direct(equal)
    print(N,S,"sizes",sizes,"cutoff",cutoff/den,"size",tail/2**N,
          "power",*[float(mass(positive,p)) for p in (F(21,40),F(11,20))],
          "80%",threshold(lambda p:5*mass(positive,p)>=4),
          "zero upper",threshold(lambda p:20*mass(nonpositive,p)<=1),
          "effective",float(1/V),"Hoeffding",sqrt(2*log(20)*V),sqrt(2*log(20)/S))
    print("extreme effective",S**2/(S-1+1/(N-S+1)),
          "no positive sheets upper",1-.05**(1/S),
          "no positive iid trials upper",1-.05**(1/N))


if __name__=="__main__":
    check()
    mechanisms()
    for N,S in ((8,3),(472,30),(128,21)):
        power_example(N,S)
    print("All invented checks passed")
