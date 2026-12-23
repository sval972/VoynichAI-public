"""Synthetic layouts only. No path selectors, image files or native text."""
from pathlib import Path
import sys,json,time,gzip,math,random,hashlib,copy
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import blue_kernel as k
from blue_kernel import np
from blue_linear_check import direct,decisions
ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/'reports/blue'
PIN='2a8b1a7ac69bfdd29636382f2b1a5662d0f2b008571b26a76448d244e9e1ff53'
ARMS=['plant','noise','style','geometry']

def read():
    b=(DIR/'denominators.json').read_bytes()
    assert hashlib.sha256(b).hexdigest()==PIN
    t=json.loads(b)
    r=t['roster']
    leaves=[]
    for p in sorted(r,key=lambda p:r[p]['leaf']):
        a=r[p]
        if not p.endswith('r'):continue
        v=p[:-1]+'v'
        if v not in t['masks'] or p not in t['masks']:continue
        b=r[v]
        assert all(a[x]==b[x] for x in ('hand','variety','split','sheet','quire'))
        keep=True
        pair=[]
        for page in (p,v):
            views={}
            for w in ('IT','ZL'):
                rows=t['masks'][page][w]
                assert len({row[0] for row in rows})==len(rows)
                ids=[(j,n) for _,_,n,u,_ in rows for j in u]
                assert len(ids)==r[page][w] and all(0<=j<n for j,n in ids)
                if len(ids)<10:keep=False
                views[w]=[len(rows),len(ids),sum(d for _,_,_,_,d in rows),sum(n for _,_,n,_,_ in rows),sum(j==0 for j,n in ids),sum(j==n-1 for j,n in ids)]
            pair.append(views)
        if keep:leaves.append({x:a[x] for x in ('leaf','hand','variety','split','quire','sheet')}|dict(pair=pair))
    assert len(leaves)==28 and {x['leaf'] for x in leaves}=={int(n) for n,v in t['decisions'].items() if v=='pair'}
    assert len({x['sheet'] for x in leaves})==19 and len({x['quire'] for x in leaves})==7
    return leaves

def rng(arm,index,key):
    return random.Random(int(hashlib.sha256(f'blue-control-v1|{arm}|{index}|{key}'.encode()).hexdigest(),16))
def make(leaves,arm,index):
    z=rng(arm,index,'latent')
    signs=[[z.choice([-1,1]) for _ in range(2)] for r in leaves]
    noise=np.array([z.gauss(0,1) for r in leaves])
    styles={(f,k):z.gauss(0,1) for f in ('quire','hand') for k in sorted({r[f] for r in leaves})}
    g=np.array([math.log1p((a['IT'][1]+a['ZL'][1])/2)-math.log1p((b['IT'][1]+b['ZL'][1])/2)
        for a,b in (r['pair'] for r in leaves)])
    stat={'plant':np.array([(a-b)/2 for a,b in signs])+.1*noise,
          'noise':noise,
          'style':np.array([styles['quire',r['quire']]+styles['hand',r['hand']] for r in leaves])+.2*noise,
          'geometry':(g-g.mean())/g.std()+.2*noise}[arm]
    views={}
    for w,flip in [('IT',.08),('ZL',.16)]:
        pr=rng(arm,index,w)
        data=[]
        for r,sg in zip(leaves,signs):
            sides=[]
            layout=[]
            for face,sign in zip(r['pair'],sg):
                lines,n,draw,total,first,last=face[w]
                side=[]
                for _ in range(n):
                    if pr.random()<.34:
                        x='tabt' if (sign==1)^(pr.random()<flip) else 'tcbt'
                    else:
                        j=pr.randrange(64)
                        x=chr(97+j//8)+('mmmmmm' if pr.random()<n/(n+40) else 'm')+chr(97+j%8)
                    side.append(x)
                sides.append(side)
                layout.append([lines,n,sum(map(len,side)),draw,n/total,first/n,(n-first-last)/n,last/n])
            data.append({x:r[x] for x in r if x!='pair'}|dict(sides=sides,layout=np.subtract(*layout)))
        views[w]=data
    return views,np.clip(.05*stat,-.90,.90)

def fixtures():
    # Constant metadata for the exact tie fixture. Ordinal parity would leak the planted sign.
    rows=[dict(sheet='s'+str(i//2),quire='q'+str(i//4),hand='a',variety='v',split='T',leaf=0,
                layout=[0,0],sides=[['tabt'],['tcbt']][::1 if i%2 else -1]) for i in range(12)]
    h=np.array([r['sheet'] for r in rows])
    y=np.array([1. if i%2 else -1. for i in range(12)])
    z=k.run(rows,y,direct)
    assert z['hit'] and z['main']['correct']==[0,12] and z['main']['ties'][0]==12
    decisions(rows,y,z)
    i,j=np.arange(2,12),np.arange(2)
    def get(r,t):return k.predict(k.arrays(r),h,t,i,j)
    a=get(rows,y)
    t=y.copy()
    t[j]=[100,-100]
    assert np.array_equal(a,get(rows,t))
    rev=copy.deepcopy(rows)
    for r in rev:r['sides'].reverse()
    np.testing.assert_allclose(get(rev,-y),-a)
    for r in rev[2:]:r['sides'].reverse()
    np.testing.assert_allclose(get(rev,y)[:,1],-a[:,1])
    u=copy.deepcopy(rows)
    u[0]['sides']=[['xxx'],['yyy']]
    u[1]['sides']=[['y'],['z']]
    assert np.max(abs(get(u,y)))<1e-12
    direct(u,y,i,j,get(u,y))
    assert not k.run(rows,y*0,direct)['hit']
    print('PASS known sign, reversal, substitution, unseen, ties, sheet omission and primal')
def wilson(n):
    p=n/40
    r=1.96
    return [round(100*(p+r*r/80+s*r*math.sqrt(p*(1-p)/40+r*r/6400))/(1+r*r/40),2) for s in (-1,1)]
def batch(arm):
    leaves=read()
    started=time.perf_counter()
    dest=DIR/arm
    dest.mkdir()
    for index in range(40):
        data,y=make(leaves,arm,index)
        out={}
        for w,rows in data.items():
            a=k.run(rows,y,direct if index==0 else None)
            decisions(rows,y,a)
            out[w]=a
        b=json.dumps(dict(predictions=out,y=y.tolist(),case=index,arm=arm),allow_nan=False,separators=(',',':')).encode()
        with (dest/f'{index:02}.json.gz').open('xb') as f:f.write(gzip.compress(b,mtime=0))
        if index%10==9:print(arm,index+1,round(time.perf_counter()-started,2),flush=True)
def summary():
    leaves=read()
    for arm in ARMS:
        ct=Counter()
        gains=[[],[]]
        for index in range(40):
            obj=json.loads(gzip.decompress((DIR/arm/f'{index:02}.json.gz').read_bytes()))
            assert obj['case']==index and obj['arm']==arm
            y=np.array(obj['y'])
            for j,w in enumerate(('IT','ZL')):
                v=obj['predictions'][w]
                decisions(leaves,y,v)
                ct[w]+=int(v['hit'])
                gains[j].append(v['main']['reduction'])
            ct['joint']+=all(v['hit'] for v in obj['predictions'].values())
        print(arm,dict(ct),[wilson(n) for n in ct.values()],np.mean(gains,1))
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode and Path.cwd().resolve()==ROOT
    arg,=sys.argv[1:]
    if arg in ARMS:batch(arg)
    else:{'check':fixtures,'summary':summary}[arg]()
