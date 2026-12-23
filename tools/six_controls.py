"""Synthetic controls. Only frozen geometry enters the generator."""
import sys,json,hashlib,math,random,statistics,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import six_frame as f,six_math as m,six_independent as b
LAWS=('stationary','drift','template','persistence','jump')
def geometry():
    return json.loads(f.o.checked('reports/six_lines/geometry.json','0a3faa4b01e5f1dfa2172f355ad1f10962088bd0dbe55f6a323afee12b3c35fc'))
def generate(layout,law,r):
    def base(i,t=0):
        if r.random()<.6:return r.randrange(8)
        return i%4+4*int(t>0 and r.random()<t)
    bank={}
    for g in layout:
        n=len(g['n'])
        template=[base(i) for i in range(max(g['n']))] if law=='template' else []
        prev=[]
        for j,length in enumerate(g['n']):
            t=0
            if law=='drift':
                t=j/max(1,n-1)
                if j%2:t=1-t
            if law=='jump':t=int(j>=n//2)
            seq=[]
            for i in range(length):
                if law=='template' and r.random()<math.sqrt(.1):x=template[i]
                elif law=='persistence' and i<len(prev) and r.random()<.10:x=prev[i]
                else:x=base(i,t)
                seq.append(x)
            key=g['page'],g['start']+j
            assert key not in bank
            bank[key]=prev=seq
    return bank
def jump(layout):
    rows=[]
    for k,g,i in f.windows(layout):
        t=[(i+j)>=len(g['n'])//2 for j in range(6)]
        # 0.16 above the shifted level iff preferred signs coincide.
        v=sum(w*(t[a]==t[c]) for a,c,w in m.EDGES)
        rows.append((g['sheet'],[v*.16/14]))
    return m.describe(rows)['mean'][0]
def interval(k,n=20):
    z=1.959963984540054
    a=k/n+z*z/(2*n)
    t=z*math.sqrt(k/n*(1-k/n)/n+z*z/(4*n*n))
    return [(a+u)/(1+z*z/n) for u in [-t,t]]
def summary(draws):
    a=[z['mean'][0] for z in draws]
    k=sum(z['passed'] for z in draws)
    return dict(passes=k,interval=interval(k),avg=m.mean([z['mean'] for z in draws]),sd=statistics.stdev(a),
                limits=[min(a),max(a)],flags={k:sum(z['flags'][k] for z in draws) for k in draws[0]['flags']})
def execute(mode):
    start=time.monotonic()
    result={}
    for w in ('IT','ZL'):
        layout=geometry()[w]['layout']
        result[w]={}
        for law in LAWS:
            name=f'{w}-{law}.json'
            path=f.OUT/name
            if not path.exists():
                assert mode=='simulate'
                draws=[]
                for j in range(20):
                    assert time.monotonic()-start<300
                    bank=generate(layout,law,random.Random(f'six/20261221/{w}/{law}/{j}'))
                    rows,raw=m.compute(layout,bank,j==0)
                    s=m.summary(rows)
                    if j==0:b.audit(b.check_layout(layout,bank,rows,raw),s)
                    draws.append(s)
                f.write(name,draws)
            draws=json.loads(path.read_bytes())
            assert len(draws)==20 and all(z['passed']==all(z['flags'].values()) for z in draws)
            s=summary(draws)
            s['expected']=dict(stationary=0,drift=0,template=0,persistence=.735*(.1-1.5*.001+.5*.00001),jump=jump(layout))[law]
            result[w][law]=s
            print(w,law,s['passes'],s['avg'][0],s['expected'],round(time.monotonic()-start,2),flush=True)
        result[w]['ok']=all(result[w][k]['passes']<=1 for k in LAWS[:3]) and result[w]['persistence']['passes']>=16
    if mode=='simulate':f.write('calibration.json',result)
    assert result==json.loads((f.OUT/'calibration.json').read_bytes())
    print('calibration',all(result[w]['ok'] for w in result))
if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['simulate'],['check'])
    execute(sys.argv[1])
