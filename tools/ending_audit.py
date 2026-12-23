"""Independent conditional moments, weights, donor arithmetic and gates."""
from math import fsum,log2,prod
from statistics import mean
from collections import defaultdict,Counter
from ending_check import close

def weights(pos):
    n=Counter(p[3] for p in pos)
    return [1/len(n)/n[p[3]] for p in pos]

def moments(data,pos,sim):
    sums=defaultdict(list)
    for p,t in zip(pos,weights(pos)):sums[p[-1]].append(t)
    for law in 'pq':
        means=[]
        var=[]
        for j,d in enumerate(data):
            vals=[(prob,log2(d['q'][e])-log2(d['p'][e])) for e,prob in enumerate(d[law]) if prob]
            mu=fsum(a*b for a,b in vals)
            v=fsum(a*b*b for a,b in vals)-mu**2
            close(sim['conditional'][j][law][0],mu)
            close(sim['conditional'][j][law][1],v)
            means.append(mu*sum(sums[j]))
            var.append(v)
        for mode in ['single','shared']:
            obj=sim['summary'][law+'_'+mode]
            close(obj['mean'],sum(means))
            close(obj['var'],sum(var[j]*a*b for j,ts in sums.items() for i,a in enumerate(ts)
                                  for k,b in enumerate(ts) if mode=='shared' or i==k))
            assert obj['minimum']==sum(t['gain']>=.001 for t in obj['draws'])
            assert obj['full']==sum(t['gain']>=.001 and t['vsF']>0 and t['worst']>0 and all(v>=95 for v in t['wins']) for t in obj['draws'])

def audit(data,pos,grades,result):
    w=weights(pos)
    s=defaultdict(list)
    gain=[]
    above=[]
    delta={k:[0.]*99 for k in 'TA'}
    count=Counter(p[-1] for p in pos)
    scores={k:0. for k in 'Fpq'}
    for p,e,t in zip(pos,grades,w,strict=True):
        d=data[p[-1]]
        D=d['D']
        n=len(D)
        r=[(i,1/len(a)) for i,(_,a) in enumerate(D) if e in a]
        def prob(z):
            if n==0:return d['F'][e]
            v=sum(t*(2 if z & (1<<i) else 1) for i,t in r)
            return (d['F'][e]+v/(n+z.bit_count()))/2
        a,b=prob(0),prob(d['b'])
        close(a,d['p'][e]);close(b,d['q'][e])
        s[p[3]].append(log2(b)-log2(a))
        gain.append(t*s[p[3]][-1])
        above.append(t*(log2(b)-log2(d['F'][e])))
        for k in scores:
            best=max(d[k])
            ix=[i for i,x in enumerate(d[k]) if abs(x-best)<=1e-12]
            if e in ix:scores[k]+=t/len(ix)
        for k in 'TA':
            for j,bits in enumerate(d['shuffle'][k]):
                delta[k][j]+=t*(log2(b)-log2(prob(bits)))
    allres=result['summary']['all']
    close(sum(gain),allres['gain']);close(sum(above),allres['vsF'])
    for k in scores:close(scores[k],allres['top'+k])
    for h,v in s.items():
        close(result['sheets'][h],mean(v))
        close(result['drop_sheet'][h],(sum(gain)*len(s)-mean(v))/(len(s)-1))
    for h,v in result['drop_gathering'].items():
        close(v,mean(mean(a) for k,a in s.items() if not k.startswith(h+'-')))
    test=result['screen']
    close(test['gain'],sum(gain));close(test['vsF'],sum(above))
    for i,k in enumerate('TA'):
        for a,b in zip(delta[k],result['contrasts'][k],strict=True):close(a,b)
        assert sum(x>1e-12 for x in delta[k])==test['wins'][i]
        assert sum(abs(x)<=1e-12 for x in delta[k])==test['ties'][i]
        flips,keys,moved,tokens=result['movement'][k]
        checks=[[0]*99 for _ in range(4)]
        for key,d in enumerate(data):
            D=d['D']
            for j,bits in enumerate(d['shuffle'][k]):
                dif=bits^d['b']
                if not dif:continue
                checks[0][j]+=dif.bit_count()
                checks[1][j]+=1
                a=Counter()
                for i,(_,opts) in enumerate(D):
                    if dif&(1<<i):
                        for b in opts:a[b]+=(1 if bits&(1<<i) else -1)/len(opts)
                if sum(abs(z) for z in a.values())>4e-12*(len(D)+bits.bit_count()):
                    checks[2][j]+=1
                    checks[3][j]+=count[key]
        assert checks==[flips,keys,moved,tokens]
    assert test['passed']==(sum(gain)>=.001 and sum(above)>0 and
          all(mean(x)<len(s)*sum(gain) for x in s.values()) and
          all(sorted(x)[4]>1e-12 for x in delta.values()))
