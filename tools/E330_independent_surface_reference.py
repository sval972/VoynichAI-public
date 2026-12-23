"""Direct sequence/count oracle; imports no fitted-model probability code."""
from fractions import Fraction as F
from collections import Counter,defaultdict
from decimal import Decimal,localcontext
from tools.E330_pilot_spec import ALPHA,STRENGTH,MAPPINGS

def expand(x,mapping):
    y='';compressed=set()
    for c in x:
        if c in mapping:compressed.add(len(y))
        y+=mapping.get(c,c)
    return y,compressed

def slots(y,mapping):
    i=0;out=[]
    while i<len(y):
        matches=[p for p in mapping.values() if y[i:i+len(p)]==p]
        if not matches:i+=1;continue
        assert len(matches)==1;p=matches[0];end=i+len(p);out.append((i,end,p,'START' if i==0 else 'INNER',y[end] if end<len(y) else '$'));i=end
    return out

def fit(records,name,kind):
    mp=MAPPINGS[name];alphabet=''.join(c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in mp);options=alphabet+'$';c2=defaultdict(Counter);c1=defaultdict(Counter);c0=defaultdict(Counter);channel=defaultdict(Counter);pooled=defaultdict(Counter);N=0
    for x,role in records:
        y,compressed=expand(x,mp);padded='^^'+y+'$'
        for i in range(2,len(padded)):
            ch=padded[i];c2[role,padded[i-2:i]][ch]+=1;c1[role,padded[i-1]][ch]+=1;c0[role][ch]+=1;N+=1
        for begin,end,p,pos,nxt in slots(y,mp):flag=begin in compressed;channel[role,p,pos,nxt][flag]+=1;pooled[p][flag]+=1
    return dict(kind=kind,name=name,mapping=mp,alphabet=alphabet,options=options,N=N,c2=dict(c2),c1=dict(c1),c0=dict(c0),channel=dict(channel),pooled=dict(pooled))

def snapshot(m):
    N=m['N'];V=len(m['options']);back=m['kind']=='BACKOFF'
    bound=ALPHA/(N+V*ALPHA)*(STRENGTH/(N+STRENGTH))**2 if back else F(1,10*N+V)
    return dict(kind=m['kind'],name=m['name'],canonical_alphabet=m['alphabet'],options=m['options'],total_training_characters=N,stop_lower_bound=bound,counts2=[dict(role=r,context=k,counts=dict(sorted(v.items()))) for (r,k),v in sorted(m['c2'].items())],counts1=[dict(role=r,previous=k,counts=dict(sorted(v.items()))) for (r,k),v in sorted(m['c1'].items())] if back else [],counts0=[dict(role=r,counts=dict(sorted(v.items()))) for r,v in sorted(m['c0'].items())] if back else [],channel=[dict(role=r,piece=p,position=z,next=c,uncompressed=v.get(False,0),compressed=v.get(True,0)) for (r,p,z,c),v in sorted(m['channel'].items())],pooled_channel=[dict(piece=p,uncompressed=v.get(False,0),compressed=v.get(True,0)) for p,v in sorted(m['pooled'].items())])

def nextp(m,role,context,c):
    v=m['c2'].get((role,context),{})
    if m['kind']=='ADDITIVE':return F(10*v.get(c,0)+1,10*sum(v.values())+len(m['options']))
    u=m['c0'].get(role,{});p=(u.get(c,0)+ALPHA)/(sum(u.values())+len(m['options'])*ALPHA)
    u=m['c1'].get((role,context[-1]),{});p=(u.get(c,0)+STRENGTH*p)/(sum(u.values())+STRENGTH)
    return (v.get(c,0)+STRENGTH*p)/(sum(v.values())+STRENGTH)

def probabilities(m,x,role):
    y,compressed=expand(x,m['mapping']);padded='^^'+y+'$';canonical=F(1);channel=F(1)
    for i in range(2,len(padded)):canonical*=nextp(m,role,padded[i-2:i],padded[i])
    for begin,end,p,pos,nxt in slots(y,m['mapping']):
        v=m['channel'].get((role,p,pos,nxt),m['pooled'].get(p,{}));q=F(2*v.get(True,0)+1,2*sum(v.values())+2);channel*=q if begin in compressed else 1-q
    return y,canonical,channel,canonical*channel

def decimal_bits(p):
    assert p>0
    with localcontext() as ctx:
        ctx.prec=64
        return float((Decimal(p.denominator).ln()-Decimal(p.numerator).ln())/Decimal(2).ln())
