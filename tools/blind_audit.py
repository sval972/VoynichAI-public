"""Independent exact enumeration and readback of saved artificial placements. Never launches the locator."""
from pathlib import Path
import json,sys,hashlib,itertools
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import blind_draw as d

def check_dp():
    from blind_place import ordered
    for a in itertools.product((-1,0,2),repeat=6):
        vals=np.reshape(a,(2,3))
        paths={}
        for x,y in itertools.product([-1,0,1,2],repeat=2):
            if x>=0 and y>=0 and y<=x:continue
            paths[x,y]=sum(vals[i,j] for i,j in enumerate((x,y)) if j>=0)
        best=max(paths.values())
        choices=[k for k,v in paths.items() if v==best]
        out=[]
        for z in zip(*choices):
            out.append(z[0] if z[0]>=0 and len(set(z))==1 else None)
        assert ordered(vals)==out

def direct(both,guesses,method):
    c=Counter()
    pair=[]
    for label,answer in zip(both,guesses,strict=True):
        good=bool(answer['row']) and all(abs(x-y)<5 for x,y in zip(answer['row'],label['baseline'],strict=True))
        c['images']+=1
        c['rows']+=int(good)
        c['row_calls']+=int(bool(answer['row']))
        for i in range(len(label['bodies'])-1):
            left,right=label['bodies'][i:i+2]
            x=1+max(left['occupied'])[0]
            y=min(right['occupied'])[0]
            pred=answer[method][i]
            c['seams']+=1
            if pred is None:c['abstain']+=1
            else:
                a,b=pred
                err=(b-y)-(a-x)
                c['calls']+=1
                c['absolute']+=abs(err)
                c['error']+=err
                c['correct' if good and x-2<=a<=x+2 and y-2<=b<=y+2 else 'wrong']+=1
            if i==label['j']:pair.append((y-x,None if pred is None else pred[1]-pred[0]))
    (u,a),(v,b)=pair
    c['units']=1
    c['unresolved' if None in (a,b) else 'ties' if a==b else 'losses' if a>b else 'wins']+=1
    return c,v-u

def tests():
    import blind_grade as g
    check_dp()
    t=dict(bodies=[dict(occupied=[(0,0),(2,0)]),dict(occupied=[(7,0)])],baseline=[10,10],j=0)
    for x,y in itertools.product((None,[3,7],[3,9],[0,4],[3,5]),repeat=2):
        for row in ([10,10],[22,22],None):
            pred=[dict(row=row,shape=[p]) for p in (x,y)]
            assert direct([t,t],pred,'shape')[0]==g.score([t,t],pred,'shape')
    print('PASS 729 optimal path tables and 75 two-image scoring cases including wrong rows')

def audit():
    folder=ROOT/'reports/blind_location/challenge'
    results=json.loads((folder/'result.json').read_bytes())
    validated={}
    for k,mode in enumerate(['clean','ordinary','repeated','contact','damage','distractor']):
        z=json.loads((folder/(mode+'.json')).read_bytes())
        out=z['placements']
        assert len(out)==200
        encode=lambda p:json.dumps(p,separators=(',',':'),sort_keys=True).encode()
        sha=lambda seq:hashlib.sha256(b'\n'.join(map(encode,seq))).hexdigest()
        assert sha(out)==z['answers']
        truth=[list(d.draw(mode,202612210000+1000*k+i)) for i in range(100)]
        assert sha(p for pair in truth for p,t in pair)==z['public']
        for method in ['shape','linear']:
            records=[]
            for i,pair in enumerate(truth):
                c,step=direct([t for p,t in pair],out[i*2:i*2+2],method)
                assert step==(0 if k==5 else 4)
                records.append(c)
            v=z['summary'][method]
            total=Counter()
            for r in records:total.update(r)
            assert total==Counter(v['totals'])
            # Resample counts with row multiplicities independently of the grader's gather-and-sum.
            b=np.random.default_rng(72201+k).integers(100,size=(2000,100))
            R=np.array([np.bincount(a,minlength=100) for a in b])
            def freq(n):return R@np.array([r[n] for r in records])
            for field,left,right in [('recovery','correct','seams'),('wrong_calls','wrong','calls'),('order','wins','units')]:
                values=sorted(freq(left)/freq(right))
                assert v['metrics'][field]==[total[left]/total[right],values[50],values[1949]]
            if method=='shape':validated[mode]=total
            elif mode=='ordinary':lin=total
    s=validated['distractor']
    p=[validated[q] for q in ('clean','ordinary')]
    assert results['ambiguous'][0]==results['ambiguous'][1]
    a=results['ambiguous'][0]
    flags=dict(recovery=min(t['correct']/t['seams'] for t in p)>=.90,
        false=max(t['wrong']/t['calls'] for t in p)<=.05,
        better=p[1]['correct']>lin['correct'],planted=min(t['wins'] for k,t in validated.items() if k!='distractor')>=80,
        null=abs(s['wins']-s['losses'])<=20,honest=bool(a['row']) and not any(a['shape'][1:3]),invariant=True)
    assert flags==results['gates'] and all(flags.values())==results['passed']
    print('PASS saved receipts, all counts, selected paired ranges and gates',flags)
if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['test']:tests()
    else:
        assert sys.argv[1:]==['audit']
        audit()
