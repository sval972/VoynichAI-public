"""Verify frozen synthetic receipts by endpoint errors, distinct widths and independent resampling."""
from pathlib import Path
from collections import Counter,defaultdict
import json,sys,random,hashlib
OUT=Path(__file__).resolve().parents[1]/'reports/whole_row'

def rank(v):
    for n in sorted(set(v),reverse=True):
        if sum(i>=n for i in v)>=6:return n
    return 0
def reconstruct(item):
    obs=item['record']
    k=obs['key']
    a,found=obs['pred']
    row=k['tracks']
    assert len(row) in range(5,10)
    intended=(k['hi'],k['lo'])
    assert len(set(intended))==2
    for i,w in enumerate(k['latent']):
        assert len(w)==(45 if item['kind']=='length' and i==k['hi'] else 35)
        assert set(w)<=set(range(4))|set(range(6,11))
    edges=set()
    for i,y in enumerate(row):
        if i==k['lost']:continue
        for j,(u,*_) in enumerate(found):
            if all(abs(1000*(u-y)+side*(a-k['slope']))<=3000 for side in (-384,384)):edges.add((i,j))
    good={(i,j) for i,j in edges if sum(x==i or y==j for x,y in edges)==1}
    assert len(good)==item['stats']['found']
    same=len(row)==len(found)
    valid=same and all((i,i) in good for i in intended)
    assert valid==item['stats']['valid']
    scores={}
    for name in ('latent','oracle','raster','returned','auto'):
        v=None
        if name in ('returned','auto'):
            if valid or (name=='returned' and same):v=[rank([a[1] for a in found[i][-1]]) for i in intended]
        elif all(k[name][i]!=None for i in intended):
            v=[rank(k[name][i]) for i in intended]
        assert v==item['stats'][name]
        scores[name]=None if v==None else (v[0]>=v[1])+(v[0]>v[1])
    return scores
def main():
    raw=(OUT/'challenge_pins.json').read_bytes()
    assert json.loads((OUT/'challenge.start').read_bytes())==hashlib.sha256(raw).hexdigest()
    assert all(hashlib.sha256((OUT.parents[1]/p).read_bytes()).hexdigest()==v for p,v in json.loads(raw).items())
    batches=defaultdict(list)
    hashes=set()
    for name,sha in json.loads((OUT/'sealed.json').read_bytes()):
        raw=(OUT/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==sha
        for v in json.loads(raw):
            hashes.add(v['sha'])
            scores=reconstruct(v)
            batches[v['kind']].append(scores)
            if v['kind']=='damage':batches['damage_'+v['record']['key']['stress']].append(scores)
    assert len(hashes)==600
    results=json.loads((OUT/'challenge.json').read_bytes())
    assert set(batches)==set(results)
    for name,rows in batches.items():
        r=results[name]
        n=len(rows)
        for m in rows[0]:
            c=Counter(z[m] for z in rows)
            t=r[m]
            assert [c[i] for i in (0,1,2,None)]==[t[k] for k in ('loss','tie','win','missing')]
            assert abs(t['low']-(2*c[2]+c[1])/(2*n))<1e-10
            assert abs(t['high']-1+(2*c[0]+c[1])/(2*n))<1e-10
        rng=random.Random('whole/resample/'+name)
        samples=[]
        for _ in range(2000):
            pair=[rows[int(n*rng.random())] for _ in range(n)]
            a=sum(z['auto'] or 0 for z in pair)
            b=sum(z['latent'] for z in pair)
            samples.append([a/(2*n),(a-b)/(2*n)])
        for k,v in enumerate(zip(*samples)):
            for q,j in enumerate([49,1949]):assert abs(sorted(v)[j]-r['resample'][k][q])<1e-10
    for name in ['clean','tilt','repeat','null','length']:
        r=results[name]
        t=r['auto']
        ok=(t['low']>=.4 and t['high']<=.6) if name in ('null','length') else (t['low']>=.6 and r['valid']>=90)
        print(name,ok)
    print('PASS 600 distinct arrays, assignment and complete resampling arithmetic')
if __name__=='__main__':
    assert sys.flags.isolated and __debug__
    main()
