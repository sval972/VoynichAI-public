"""Independent synthetic mechanisms with identical eligible masks. No native features."""
import sys,json,random,gzip,time,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import blue_channels as c
import blue_sim as sim
from blue_measure import np
from blue_linear_check import decisions
DIR=sim.ROOT/'reports/E2415/stress'
ARMS=('workshop','acquisition','coupled','rare03','rare01')

def make(case,arm,leaves,geometry):
    def rand(s):
        key=f'E2415-limit-1|{arm}|{case}|{s}'.encode()
        return random.Random(int(hashlib.sha256(key).hexdigest(),16))
    z=rand('state')
    q={q:z.choice([-1,1]) for q in sorted({t['quire'] for t in leaves})}
    hand={h:z.choice([-1,1]) for h in sorted({t['hand'] for t in leaves})}
    views={'IT':[],'ZL':[]}
    streams={w:rand(w) for w in views}
    rate={'rare03':.03,'rare01':.01}.get(arm,.20)
    y=[]
    for r in leaves:
        sig=[]
        residual=[geometry['f'+str(r['leaf'])+f]['residual'] for f in 'rv']
        for j in range(2):
            if arm=='workshop':val=(1-2*j)*(.65*q[r['quire']]+.35*hand[r['hand']])+.55*z.gauss(0,1)
            elif arm=='coupled':val=residual[j]
            else:val=z.choice([-1,1])
            sig.append(val)
        a,b=residual if arm in ('coupled','acquisition') else sig
        sigma=.2 if arm=='workshop' else (.10 if arm.startswith('rare') else .15)
        y.append(.05*((a-b)/2+sigma*z.gauss(0,1)))
        for w,pr in streams.items():
            sides=[]
            layout=[]
            for sign,face in zip(sig,r['pair'],strict=True):
                lines,n,draw,total,first,last=face[w]
                side=[]
                for _ in range(n):
                    if pr.random()<rate:
                        word='tabt' if (sign>=0)^(pr.random()<(.08 if w=='IT' else .16)) else 'tcbt'
                    else:
                        k=pr.randrange(64)
                        word=chr(97+k//8)+('mmmmmm' if pr.random()<n/(40+n) else 'm')+chr(97+k%8)
                    side.append(word)
                layout.append([lines,n,sum(map(len,side)),draw,n/total,first/n,(n-first-last)/n,last/n])
                sides.append(side)
            views[w].append({k:v for k,v in r.items() if k!='pair'}|dict(layout=np.subtract(*layout),sides=sides))
    return views,np.clip(y,-.9,.9)

def batch(arm):
    start=time.perf_counter()
    leaves=sim.read()
    geometry=json.loads((sim.DIR/'denominators.json').read_bytes())['roster']
    d=DIR/arm
    d.mkdir(parents=True)
    for case in range(40):
        views,y=make(case,arm,leaves,geometry)
        results={}
        for w,x in views.items():
            score=sim.k.run(x,y,c.m.verify_design if case==0 else None)
            decisions(x,y,score)
            results[w]=score
        blob=json.dumps(dict(arm=arm,index=case,y=y.tolist(),results=results),allow_nan=False,separators=(',',':')).encode()
        with (d/f'{case:02}.gz').open('xb') as f:f.write(gzip.compress(blob,mtime=0))
        if case%10==9:print(arm,case+1,round(time.perf_counter()-start,2),flush=True)

def tabulate():
    leaves=sim.read()
    for arm in ARMS:
        flags=[]
        for case in range(40):
            v=json.loads(gzip.decompress((DIR/arm/f'{case:02}.gz').read_bytes()))
            assert (v['arm'],v['index'])==(arm,case)
            hits=[]
            for w in ('IT','ZL'):
                score=v['results'][w]
                decisions(leaves,np.array(v['y']),score)
                hits.append(score['hit'])
            flags.append(hits+[all(hits)])
        n=np.sum(flags,axis=0)
        print(arm,n,sim.wilson(int(n[-1])))
if __name__=='__main__':
    assert sys.flags.isolated and sys.dont_write_bytecode and __debug__
    a,=sys.argv[1:]
    if a=='summary':tabulate()
    elif a in ARMS:batch(a)
    else:raise ValueError
