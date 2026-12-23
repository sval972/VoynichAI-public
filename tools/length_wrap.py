"""S. Synthetic books only. Equal class, cell and offer averages."""
import sys,hashlib,itertools,random,json,math
from collections import defaultdict,Counter
from fractions import Fraction as F
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'reports/length_stock'
MODES=('external','free','paid','compressed')
REG=('short-equal','short-ranked','long-equal','long-ranked')
def seed(*key):return random.Random(int(hashlib.sha256(repr(('wrap-Q-1',key)).encode()).hexdigest(),16))
def fit(m,b,g,w):
    if m=='free':return b<=w
    if m=='paid':return b+20*g<=w
    assert m=='compressed'
    regular=b+20*g
    return regular-min(10*g,max(0,regular-85*w//100)//2)<=w
def wrap(m,stream,weights,caps):
    lines=[];p=0
    while p<len(stream):
        w,num=caps[len(lines)];b=0;j=p
        while j<len(stream):
            b+=sum(map(weights.get,stream[j]))
            if (j-p>=num if m=='external' else not fit(m,b,j-p,w)):break
            j+=1
        assert j>p
        lines.append(stream[p:j]);p=j
    assert list(itertools.chain.from_iterable(lines))==stream
    return lines
def short_check():
    for vals in itertools.product([1,2,3],repeat=5):
        stream=['x'*n for n in vals]
        caps=[(57,2),(67,3)]*3
        for m in MODES:
            ok=[]
            for B in itertools.product([False,True],repeat=4):
                starts=[0]+[i+1 for i,b in enumerate(B) if b]+[5]
                cand=[]
                for i,(l,r) in enumerate(zip(starts,starts[1:])):
                    W,t=caps[i]
                    valid=[]
                    for end in range(l+1,6):
                        z=sum(vals[l:end])*10;g=end-l-1
                        good={'external':g<t,'free':z<=W,'paid':z+20*g<=W,
                            'compressed':z+10*g<=W and z+20*g<=2*W-85*W//100}[m]
                        if good:valid.append(end)
                    if r!=max(valid):break
                    cand.append(stream[l:r])
                else:ok.append(cand)
            assert ok==[wrap(m,stream,{'x':10},caps)]
    # Same letters. Only the split version fits under the
    # strict three-word minimum for this particular reflow.
    for join in (True,False):
        s=['abcdefghi','abcdefgh' if join else 'abcd']+([] if join else ['efgh'])+['i','abcdefghi']
        L=wrap('free',s,dict.fromkeys('abcdefghi',10),[(90,2)]*5)
        assert len(L)==3 and (len(L[1])<3)==join
def generate(reg,phase,i):
    lengths=[2,3,4,5,6,7] if reg.startswith('short') else [5,6,7,8,9,10]
    def pick(r,n):return r.choices(range(n),weights=[1/(i+1) if 'ranked' in reg else 1 for i in range(n)])[0]
    r=seed(reg,phase,i,'lex')
    abc='abcdefghijklmno'
    words=[''.join(r.choices(abc,k=n)) for n in [8]*6+lengths*3]
    assert len(set(words[:6]))==6
    for h in range(3):
        pen=seed(reg,phase,i,'hand',h)
        shift=pen.choice([-1,0,1])
        wt={c:pen.randint(8,12)+shift for c in abc}
        for g in range(5):
            pr=seed(reg,phase,i,'width',h,g)
            caps=[(pr.randint(340,660),pr.randint(6,11)) for _ in range(80)]
            r=seed(reg,phase,i,'body',h,g)
            s=[]
            for _ in range(40):
                if r.random()<.32:
                    a=words[pick(r,6)]
                    s.extend([a] if r.random()<.5 else [a[:4],a[4:]])
                else:s.append(words[6+pick(r,18)])
            yield h,g,s,wt,caps
def scores(book,m):
    P=defaultdict(list);count=Counter()
    for h,g,s,w,caps in book:
        lines=wrap(m,s,w,caps)
        count['rows']+=len(lines)
        for row in lines[1:-1]:
            t=''.join(row)
            if len(row)<3 or len(t)<8:continue
            count['admit']+=1
            cuts=set(itertools.accumulate(map(len,row[:-1])))
            for c in range(4,len(t)-3):P[t[c-4:c+4],h].append((len(t),g,int(c in cuts)))
    U=[defaultdict(list) for _ in range(6)]
    for (key,h),sites in P.items():
        N=[0]*6;B=[0]*6
        for (l,g,y),(r,j,z) in itertools.combinations(sorted(sites),2):
            if r-l<8 or g==j:continue
            N[5]+=1;B[5]+=y-z
            N[g]+=1;B[g]+=y-z;N[j]+=1;B[j]+=y-z
        if N[5]:
            count['pairs']+=N[5]
            U[5][key].append(F(B[5],N[5]))
            for j in range(5):
                if N[5]!=N[j]:U[j][key].append(F(B[5]-B[j],N[5]-N[j]))
    def value(G):return sum(sum(a)/len(a) for a in G.values())/len(G) if G else None
    v=list(map(value,U))
    def test(k):return None not in v and k*v[-1]>=F(1,20) and all(k*x>0 for x in v)
    return dict(count=count,classes=list(map(len,U)),values=[None if x is None else float(x) for x in v],
                pos=test(1),neg=test(-1))
def interval(k,n=40):
    z=1.95996398454
    return [round((k+z*z/2+i*z*math.sqrt(k*(1-k/n)+z*z/4))/(n+z*z),5) for i in (-1,1)]
def make(phase,i,reg):return {m:scores(list(generate(reg,phase,i)),m) for m in MODES}
def show(data):
    import statistics as st
    for m in MODES:
        d=[v[m] for v in data]
        x=[z['values'][-1] for z in d if z['values'][-1] is not None]
        print(m,len(x),round(st.mean(x),4) if x else None, round(st.stdev(x)/math.sqrt(len(x)),4) if len(x)>1 else None,
            round(st.mean([z['count'].get('pairs',0) for z in d]),1),[sum(z[k] for z in d) for k in ('pos','neg')],flush=True)
if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['practice']:
        short_check()
        for r in REG:show([make('practice',0,r)])
    else:
        mode,r=sys.argv[1:];assert mode in ('held','read') and r in REG
        p=D/('wrap-'+r+'.json')
        if mode=='held':
            with p.open('x') as out:
                for i in range(40):
                    out.write(json.dumps(make('held',i,r),sort_keys=True)+'\n');out.flush()
        data=list(map(json.loads,p.read_text().splitlines()));assert len(data)==40
        show(data)
