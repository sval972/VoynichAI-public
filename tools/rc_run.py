"""Bounded separate E2427 stages."""
from pathlib import Path
import sys,time
from fractions import Fraction as F
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rc_frame as f,rc_score as s,rc_graph as g
laws=('transfer','context','sheet','mixed')
def frame():
    rows=f.load('frame')
    S=f.sites(rows);B=f.pools(S);E=f.edges(S,B)
    assert len(S)==48683 and len(E)==151 and sum(map(len,E.values()))==530
    return rows,S,B,E
def cal():
    batches=[f.load('sim%03d'%i) for i in range(100)]
    out={}
    for law in laws:
        vals=[x[law] for x in batches]
        n=sum(x['passed'] for x in vals)
        out[law]=dict(calls=n,passed=n>=80 if law=='transfer' else n<=5,
           before=float(sum(F(x['before']) for x in vals)/100),
           mean=[float(sum(F(x['main']['values'][j]) for x in vals)/100) for j in range(5)],
           fails={k:sum(not x['checks'][k] for x in vals) for k in vals[0]['checks']})
    return out
def measure(rows,S,B,E,Z,strict):
    M=s.clock(S,E)
    table={k:s.info(M[k],Z) for k in ('main','six')}
    for key,test in [('labels',lambda a,b:a.ihl==b.ihl),('intersection',lambda a,b:a.ihl==b.ihl and a.mask==b.mask),
                     ('across',lambda a,b:a.q!=b.q),('strict',lambda a,b:strict[a.line] and strict[b.line])]:
        table[key]=s.info(f.restrict(E,lambda i,j:test(S[i],S[j])),Z)
    table['reverse']=s.info(f.edges(S,B,Z),[x.y for x in S])
    drop=s.omits(M,Z)
    null=s.permutations(S,B,E,np.array(Z,dtype='int8'),'development',999)
    main=table['main']
    tests=dict(effect=F(main['values'][0])>=F(1,5),six=bool(table['six']) and F(table['six']['values'][0])>0,
               confirmed=main['confirmed']>=20,reference=null['wins']>=950)
    for k in ('sheet','gathering','middle'):
        t=[v for tag,v in drop.items() if tag.startswith(k+'/')]
        tests[k]=bool(t) and all(v and F(v['values'][0])>0 for v in t)
    return dict(table=table,drop=drop,tests=tests,passed=all(tests.values()),curve=s.bounds(E,Z),
       boot=s.bootstrap(S,E,Z),reference=null,extension=s.extend(rows,S,E))
def main():
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):raise RuntimeError
    f.verify('lock');f.verify('admission')
    def start(k):(f.D/(k+'.start')).touch(exist_ok=False)
    task=sys.argv[1]
    if task=='calibration':
        t=cal()
        f.save(task,t);print(t)
        return
    rows,S,B,E=frame()
    if task=='batch':
        M=s.clock(S,E)
        for j in range(*map(int,sys.argv[2:])):
            assert 0<=j<100
            tag='sim%03d'%j
            t=time.monotonic()
            start(tag)
            z={k:s.simulate(S,B,M,j,k) for k in laws}
            f.save(tag,z)
            if j%5==4 or j==0:print(j,round(time.monotonic()-t,2),flush=True)
    elif task=='target':
        assert cal()==f.load('calibration')
        start(task)
        copy,loss,answer=f.read(True)
        assert rows==copy and loss==f.load('loss')
        strict=[x for x,y in answer]
        Z=[v for x,y in answer for v in y]
        assert len(Z)==len(S) and set(Z)<={-1,0,1}
        f.save('answers',dict(Z=Z,strict=strict))
        result=measure(rows,S,B,E,Z,strict)
        f.save('score',result)
        print(result['tests'])
    elif task=='conflicts':
        start(task)
        assert f.load('score')['table']['main']['strings']==151
        z=g.fixed(S,B,f.load('answers')['Z'])
        f.save('conflicts',z)
        print(z['joint'],z['cross'],z['site'][0],z['certificate']['line']['n'],z['certificate']['sheet']['n'],z['certificate']['row_cover'][:2])
    else:raise ValueError
if __name__=='__main__':main()
