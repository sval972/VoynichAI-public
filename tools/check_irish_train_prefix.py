"""Independent arithmetic, text alignment and falsification for Irish TRAIN."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import irish_train_prefix as main
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations,product
import unicodedata as ud
import re

V='aeiouáéíóú'


def second_parse(raw):
    # Align each form to original text at the moving character cursor.
    out=[]
    for s,block in enumerate(raw.decode().rstrip('\n').split('\n\n')):
        fields=block.split('\n')
        text=fields[1].split(' = ',1)[1]
        j=0
        rows=[]
        for line in fields[2:]:
            a=line.split('\t')
            assert text.startswith(a[1],j)
            start=j
            j+=len(a[1])
            w=ud.normalize('NFC',text[start:j].lower())
            space=text[j:j+1]==' '
            if j<len(text):
                assert space==('SpaceAfter=No' not in a[-1])
            j+=space
            ok=(all(ud.category(z)[0]=='L' for z in w)
                and re.fullmatch(r'(?:_|SpaceAfter=No|NamedEntity=[^|]+)(?:\|(?:SpaceAfter=No|NamedEntity=[^|]+))*',a[-1]))
            rows.append((w,bool(ok),space))
        assert j==len(text)
        for i,((a,valid,sep),(b,good,_)) in enumerate(zip(rows,rows[1:]),2):
            if valid and good and sep and re.match('[h]?['+V+']',b):
                x,z=(re.sub('^h(?=['+V+'])','',v) for v in (a,b))
                out.append(((s,i),(x,z),a[-1],int(z!=b)))
    return out


def weights_by_ratio(margins,r):
    out=[F(1)]
    for n,y,m in margins:
        start=max(0,m+y-n)
        weights=[F(1)]
        for j in range(start,min(m,y)):
            weights.append(weights[-1]*F(r*(y-j)*(m-j),(j+1)*(n-y-m+j+1)))
        if len(weights)==1:
            continue
        # Multiply integer ratios instead of binomial coefficients.
        from math import lcm
        scale=lcm(*(v.denominator for v in weights))
        weights=[int(v*scale) for v in weights]
        row=[0]*(len(out)+len(weights)-1)
        for i,x in enumerate(out):
            for j,w in enumerate(weights):
                row[i+j]+=int(x)*w
        out=row
    return out


def law(margins,r):
    out=weights_by_ratio(margins,r)
    return [F(x,sum(out)) for x in out]


def one_exact(edges):
    # Enumerate the binary decisions of each mixed key before grouping by base.
    keys=defaultdict(list)
    for e in edges:
        keys[e.key].append(e.h)
    common=defaultdict(Counter)
    mixed=[]
    for (l,b),v in keys.items():
        common[b].update(n=1,y=int(l[-1] in V),m=int(all(v)))
        if min(v)!=max(v):
            mixed.append((b,(v.count(0),v.count(1))))
    assert 2**len(mixed)<=10000
    active={b for b,odds in mixed}
    fixed=[(v['n'],v['y'],v['m']) for b,v in common.items() if b not in active]
    fixed_law=[]
    for r in (2,4):
        w=weights_by_ratio(fixed,r)
        fixed_law.append([sum(w[i:]) for i in range(len(w)+1)])
    def joint(row):
        # Conditional on the variable part's score, sum the fixed part's tail.
        laws=[weights_by_ratio(row,r) for r in (2,4)]
        def tail(k,index):
            w,c=laws[index],fixed_law[index]
            num=sum(f*c[max(0,min(len(c)-1,k-j))] for j,f in enumerate(w))
            return F(num,sum(w)*c[0])
        a,h=0,len(laws[0])+len(fixed_law[0])-2
        while h-a>1:
            k=(a+h)//2
            if tail(k,0)>F(1,100):
                a=k
            else:
                h=k
        return tail(h,0),tail(h,1)
    states=Counter()
    for bits in product((0,1),repeat=len(mixed)):
        m=Counter()
        count=1
        for value,(b,odds) in zip(bits,mixed):
            count*=odds[value]
            m[b]+=value
        states[tuple(sorted((common[b]['n'],common[b]['y'],common[b]['m']+m[b]) for b in active))]+=count
    avg=Counter()
    for row,count in states.items():
        a,z=joint(row)
        avg.update(size=count*a,power=count*z)
        for n,y,k in fixed+list(row):
            w=min(y,k)-max(0,k+y-n)
            avg.update(width=count*w,variable=count*int(w>0),active_slots=count*n*int(w>0),
                       slots=count*n,cues=count*y,marks=count*k,variants=count*int(0<k<n))
    ans,pow_pair=main.expected(edges)
    for k in ('width','variable','active_slots','slots','cues','marks','variants'):
        assert F(avg[k],states.total())==ans[k]
    assert list(pow_pair)==[avg[k]/states.total() for k in ('size','power')]
    print('independent representative check',len(mixed),'mixed keys',len(states),'distinct sorted states')


def review(edges):
    grouped=defaultdict(Counter)
    for _,(_,b),end,m in edges:
        grouped[b][(end,m)]+=1
    margins=[]
    delta=Counter()
    parts={}
    for b,g in grouped.items():
        n=g.total()
        y=sum(v for (c,h),v in g.items() if c in V)
        m=sum(v for (c,h),v in g.items() if h)
        margins.append((n,y,m))
        contrib=Counter()
        for (c,h),v in g.items():
            contrib[c]+=F(v*(n*h-m),n)
        for c,d in contrib.items():
            delta[c]+=d
        parts[b]=contrib
    letters=sorted(delta)
    chosen={}
    for b,p in parts.items():
        best=max([F()]+[delta[c]-p[c] for c in letters])
        chosen[b]=next((c for c in letters if best and delta[c]-p[c]==best),None)
    x,z=(law(margins,r) for r in (2,4))
    k=next(i for i in range(len(x)+1) if sum(x[:i])>=F(99,100))
    return sorted(margins),chosen,(sum(x[k:]),sum(z[k:]))


def check(edges):
    fields=[(e.pos,e.key,e.end,e.h) for e in edges]
    m,c,p=review(fields)
    grouped=main.makecells(edges)
    assert m==sorted(main.shape(row)[:3] for row in grouped.values())
    assert main.scores(grouped)==c
    assert main.power(m)==p
    for learn in [False,True]:
        o=main.evaluate(edges,learn)
        agreement=Counter()
        for e in edges:
            rule=c[e.key[1]] if learn else V
            if rule:
                agreement[e.key[1],e.end in rule,e.h]+=1
        stats=Counter()
        sums=[]
        for b in grouped:
            if learn and not c[b]:
                continue
            a,b0,l,d=(agreement[b,x,h] for x,h in [(1,1),(1,0),(0,1),(0,0)])
            stats.update(bases=1,slots=a+b0+l+d)
            sums.append(F(a*d-l*b0,a+b0+l+d))
            if (a+b0)*(l+d):
                stats.update(both=1,variable=int((a+l)*(b0+d)>0))
                stats['positive' if a*d>l*b0 else 'negative' if a*d<l*b0 else 'tie']+=1
        assert (stats,sum(sums),max(sums,default=0))==o[:3]


def fake():
    make=lambda seq:[main.Edge((i,1),a,b) for i,(a,b) in enumerate(seq)]
    same=make([('xa','ha'),('xz','a'),('ye','he'),('yt','e')])
    # A producer adds h before these vowel bases after vowel endings.
    generated=[('h' if e.end in V else '')+e.key[1] for e in same]
    lexical=[e.right for e in same]
    assert generated==lexical and [e.key[1] for e in same]!=lexical
    assert main.evaluate(same,False)[1]==1
    assert main.evaluate(same,True)[1]==0
    # In a held context, the winning vowel appears only before a plain
    # exception, despite the aggregate vowel effect remaining positive.
    weak=make([('xa','ha'),('xz','a'),('ye','he'),('ye','he'),('yt','e'),('xa','e')])
    assert main.scores(main.makecells(weak))['e']=='a'
    assert main.evaluate(weak[2:],False)[1]>0 and main.shape(weak[2:],'a')==(4,1,2,0)
    assert main.evaluate(make([('ax','u')]),True)[0]['bases']==0
    dominant=make([('xa','ha')]*20+[('xz','a'),('qa','he'),('qz','e')])
    assert main.evaluate(dominant,False)[0]['positive']==2
    check(dominant)
    # All choices recomputed from scratch without ANY instance of held right
    # base, including overlap where that form is the next left word.
    for flags in product((0,1),repeat=6):
        words=['xa']+[('h'*h)+z for h,z in zip(flags,['a','e','a','u','e','a'])]
        edges=make(list(zip(words,words[1:])))
        check(edges)
        for b in main.makecells(edges):
            changed=[('' if main.mark(w) else 'h')+main.base(w) if main.base(w)==b else w for w in words]
            altered=make(list(zip(changed,changed[1:])))
            for keep in [False,True]:
                original,updated=([e for e in seq if not keep or sum(u.key==e.key for u in seq)==1]
                                  for seq in [edges,altered])
                assert [e.key for e in original]==[e.key for e in updated]
                assert main.scores(main.makecells(original)).get(b)==main.scores(main.makecells(updated)).get(b)
                if b in main.makecells(original):
                    train=[e for e in original if e.key[1]!=b]
                    scores={c:sum(F(sum(e.h for e in row if e.end==c))-
                              F(sum(e.h for e in row)*sum(e.end==c for e in row),len(row))
                              for row in main.makecells(train).values()) for c in {e.end for e in train}}
                    win=max([0]+list(scores.values()))
                    assert main.scores(main.makecells(original))[b]==(min(c for c in scores if scores[c]==win) if win else None)
    for r in [2,4]:
        for n in range(1,8):
            for y,m in product(range(n+1),repeat=2):
                ct=Counter(sum(j<y for j in v) for v in combinations(range(n),m))
                masses=[ct[i]*r**i for i in sorted(ct)]
                assert law([(n,y,m)],r)==[F(x,sum(masses)) for x in masses]
    assert main.norm('HA\u0301')=='há' and main.barrier('h-a','_')=='dash'
    one_exact(make([('a','ha'),('a','a'),('x','a'),('a','he'),('a','e'),('y','e')]))
    one_exact(make([(str(j)+z,'h'*int(z=='a')+'a'+str(j)) for j in range(9)
                    for z in ['a','r','t']]+[('1a','a1')]))
    print('invented invariance, counterexamples and exact tails passed')


def train():
    raw=main.TRAIN.read_bytes()
    words,edges,_=main.parse(raw)
    second=second_parse(raw)
    assert second==[(e.pos,e.key,e.end,e.h) for e in edges]
    counts=Counter(e[1] for e in second)
    for roster in (edges,[e for e in edges if counts[e.key]==1]):
        check(roster)
        check([e for e in roster if all('Typo=Yes' not in words[e.pos[0],j][0][5].split('|')
                                    for j in (e.pos[1]-1,e.pos[1]))])
    one_exact(edges)
    print('TRAIN text, positions, pair identities, margins, held-base sums, size and power independently verified')


if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['invented'],['train'])
    fake() if sys.argv[1]=='invented' else train()
