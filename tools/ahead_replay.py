"""Read-only verification of E2425 archives. Does not fit or retrieve manuscript text."""
from pathlib import Path
import sys,math,hashlib
from statistics import fmean
from collections import Counter,defaultdict
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ahead_frame as a,ahead_grade as g
def same(x,y): np.testing.assert_allclose(x,y,rtol=0,atol=2e-11)
def check(w,name,C,G,z):
    path=a.OUT/(w+'_'+name+'.npz')
    with np.load(path,allow_pickle=False) as d:
        assert set(d.files)=={'P','ids'} and list(d['ids'])==[str(c.key) for c in C]
        P=d['P']
    assert len(C)==len(set(x.key for x in C)) and P.shape==(len(C),41)
    assert np.all((0<P)&(P<1))
    g.audit(C,G,P,z)
    n=Counter()
    scores=defaultdict(list)
    bins=[[[] for _ in range(10)] for _ in range(2)]
    for c,v in zip(C,P):
        y=G[c.key][0]
        if y==None:continue
        n[y]+=1
        p=[min(.999,max(.001,float(u))) for u in v[:2]]
        for j,u in enumerate(p):
            bins[j][int(10*u)].append((u,y))
        scores[c.row.sheet].append([(u-y)**2 for u in p])
    same([fmean(fmean(t[j] for t in B) for B in scores.values()) for j in [0,1]],z['Brier'])
    same([[[len(b),sum(u for u,y in b),sum(y for u,y in b)] for b in group] for group in bins],z['bins'])
    assert n[1]==z['marks'] and n.total()==z['graded'] and len(scores)==len(z['bysheet'])
    for j,k in enumerate(z['log']):
        assert k['gradient']<2e-7
        assert k['held']==sum(len(c.row.ids) for c in C if c.fold==j)
        assert k['tokens']==sum(len(c.row.ids) for c in C if c.fold!=j and G[c.key][0]!=None)
        assert len(k['changed'])==39 and 0<=min(k['changed'])<=max(k['changed'])<=k['movable']<=k['tokens']
    print(path.name,len(C),n.total(),len(scores),hashlib.sha256(path.read_bytes()).hexdigest())
def decide(z):
    l=z['all'];r=z['reduced']
    v=l['losses']
    return [v[0]-v[1]>=.005,sum(t>v[1] for t in v[2:])>=38,
            all(d>0 for d in l['sheet'].values()),all(d>0 for d in l['gathering'].values()),
            r['losses'][1]<r['losses'][0],l['matched']['all']['credit'][1]>l['matched']['all']['credit'][0]]
def main():
    a.verify(a.load('lock'));a.verify(a.load('admission'))
    v,h,f=a.layout()
    for w in a.V:
        z=a.load(w)
        C=list(a.forward(v[w],h,f))
        G=a.grades(v[w],C)
        assert {c.key:(c.k,G[c.key][0]) for c in C}==a.independent(v[w])
        check(w,'all',C,G,z['all'])
        check(w,'reduced',[c for c in C if not c.row.sheet.startswith('q20-')],G,z['reduced'])
        assert decide(z)==list(z['checks'].values()) and z['call']==all(decide(z))
        print(w,decide(z))
    for k,t in a.load('calibration').items():
        n=Counter()
        for i in range(20):
            U=a.load(f'case{i:02}')[k]
            for w in a.V:
                d=U[w]['all'];m=d['matched']['all']['credit']
                passed=(d['gains'][0]>=.005 and sum(d['gains'][0]>x for x in d['gains'][1:])>=38 and
                  min(d['sheet'].values())>0 and min(d['gathering'].values())>0 and m[1]>m[0] and U[w]['reduced']['gains'][0]>0)
                assert passed==U[w]['call']
                n[w]+=passed
            n['joint']+=U['IT']['call'] and U['ZL']['call']
        assert dict(n)==t['calls'] and t['passes']==(n['joint']>=16 if k=='planted' else max(n.values())<=1)
    import paragraph_distance_cases as d
    ix=d.directions()
    rows,_=d.cook(ix,False)
    C=list(a.forward(rows,dict.fromkeys(ix),{k:j%5 for j,k in enumerate(ix,3)}))
    grades=a.independent(rows)
    check('recipe','all',C,{k:(y,None) for k,(_,y) in grades.items()},a.load('recipe')['result']['all'])
    print('saved output audits passed')
if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):raise RuntimeError
    main()
