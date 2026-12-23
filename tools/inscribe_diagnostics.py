"""Read only E2423 numeric receipts. Reconcile reporting subsets and artificial draws."""
import bisect,gzip,json,random,sys,hashlib
from pathlib import Path
from math import exp2,fsum
from itertools import accumulate
from statistics import fmean
from collections import Counter,defaultdict
O=Path(__file__).resolve().parents[1]/'reports'/'inscription_transfer'

def raw(p):return (O/p).read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(raw(p+'.json'))
def close(a,b):assert abs(a-b)<1e-10
def summarize():
    assert __debug__
    for key in ['result','grades','predicted']:
        assert sha(raw(key+'.json'))==read('audit')[key]
    assert sha(raw('support.json'))==read('lock')['reports/inscription_transfer/support.json']
    positions=read('support')['positions']
    both=set(map(tuple,positions['IT']))&set(map(tuple,positions['ZL']))
    for w,res in read('result').items():
        z=raw(w+'.gz')
        assert sha(z)==read('predicted')['views'][w]['sha']
        item=json.loads(gzip.decompress(z))
        rec=item['table']['questions']
        a=read('grades')[w]
        pts=positions[w]
        count=Counter(p[3] for p in pts)
        mass=[1/(len(count)*count[h]) for _,_,_,h,_,_ in pts]
        tails=Counter()
        gains=defaultdict(lambda:defaultdict(list))
        shift=[]
        for t,i,p,wt in zip(rec,a,pts,mass,strict=True):
            j=[v for v in range(len(t['p'])) if t['p'][v]==max(t['p'])]
            k=[v for v in range(len(t['q'])) if t['q'][v]==max(t['q'])]
            assert len(j)==len(k)==1
            tails[i in j,i in k]+=1
            g=t['q'][i]-t['p'][i]
            group=t['novel'][i]
            labels=['all',p[-1],f'unseen_{group}','familiar' if group==0 else 'new',
                    'constant' if min(t['b'])==max(t['b']) else 'change']
            if tuple(p) in both:labels.append('common')
            for role in labels:gains[role][p[3]].append(g)
            shift.append(g*wt)
        for role,hs in gains.items():
            close(res[role]['gain'],fmean(map(fmean,hs.values())))
            assert res[role]['n']==sum(map(len,hs.values())) and res[role]['sheets']==len(hs)
        close(fsum(shift),res['all']['gain'])
        print(w,len(shift),sum(len(t['p']) for t in rec),tails)
        print('weighted gain and loss',fsum(x for x in shift if x>0),fsum(x for x in shift if x<0))
        for law in 'pq':
            tab=item['sensitivity']['summary'][law]
            cdf=[list(accumulate(exp2(v) for v in r[law])) for r in rec]
            for j,s in enumerate(tab['draws']):
                rng=random.Random('inscribe/draw/%s/%s/%d'%(w,law,j))
                cuts=[bisect.bisect_left(d,rng.random()) for d in cdf]
                close(s,fsum(wt*(r['q'][k]-r['p'][k]) for wt,k,r in zip(mass,cuts,rec,strict=True)))
            assert tab['screen']==sum(v>=.001 for v in tab['draws']) and len(tab['draws'])==100
            print(law,tab['mean'],tab['var'],tab['screen'])
        assert len(count)==res['all']['sheets']
        for key in ['drop_sheet','drop_source','drop_gathering','remove_type','stress']:
            t=res[key]
            x=[v-res['all']['gain'] for v in (t.values() if isinstance(t,dict) else t)]
            print(key,min(x),max(x),sum(abs(d)<=1e-12 for d in x))
    print('PASS')
if __name__=='__main__':summarize()
