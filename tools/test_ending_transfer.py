"""No source access. Engine and aggregation checks."""
import sys,json,itertools,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ending_run as r,ending_frame as f,ending_eval as e,ending_laws as m,ending_audit as a
from ending_check import close

def test():
    stock=['aaaaa','aaaab','baaaa','baacc','caacc','caadd','daaaa','daaff','eaaaa','eaabb','faagg']
    lines=[]
    for j in range(6):
        v=['aaaaz','aaaaz'] if j in (0,5) else stock+(['aaaay'] if j==3 else [])
        lines.append(f.cov.Line('IT','p','g','train',f'q{j}-2',j%5,'1','H','A',0,'p.'+str(j),'P0',
                                'strict' if j else 'uncertain',tuple(['aa']+v+['ab'])))
    x,k,_=f.frame(lines,'support')
    q=r.table('toy',lines,f.capacity(x,k))
    y=r.grades(lines,x)
    pos=x['positions']
    assert y==[24]*4+[23] and len(q)==2
    sims=e.sensitivity('test',q,pos)
    a.moments(q,pos,sims)
    result=e.score('test',q,pos,y,set())
    a.audit(q,pos,y,json.loads(f.encode(result)))
    assert result['summary']['outside']['n']==5 and result['summary']['all']['gain']==0
    y=[m.IX['cc']]*4+[m.IX['dd']]
    res=e.score('test',q,pos,y,{tuple(pos[0][:6])})
    a.audit(q,pos,y,res)
    assert res['summary']['common']['n']==1
    # Exact small laws with known likelihoods on two allowed endings.
    one=dict(F=[.5,.5],p=[.5,.5],q=[5/12,7/12],D=[[1,[0]],[2,[1]]],b=2,shuffle={'T':[2]*99,'A':[1]*99})
    v=e.sensitivity('toy',[one,one],pos)
    a.moments([one,one],pos,v)
    for law in 'pq':
        for mode in ['single','shared']:
            rows=[]
            for z in itertools.product((0,1),repeat=5 if mode=='single' else 2):
                probs=math.prod(one[law][i] for i in z)
                h=z if mode=='single' else [z[0]]*4+[z[1]]
                rows.append((probs,sum(t*math.log2(one['q'][b]/.5) for t,b in zip(a.weights(pos),h))))
            mean=sum(t*x for t,x in rows)
            z=v['summary'][law+'_'+mode]
            close(mean,z['mean'])
            close(sum(t*(x-mean)**2 for t,x in rows),z['var'])
    assert e.hits([.5,.5],0)==.5
    for gain in [0,.001]:
        for k in (94,95):
            for lower in [0,.00001]:
                val=[gain,.002]+([.01]*k+[0.]*(99-k))*2
                assert e.screen(val,lower)['passed']==(gain==.001 and lower>0 and k==95)
    print('PASS all stages on synthetic rows, independent grades, outside, within and repeated answers, fractional ties, thresholds, enumerated moments')
if __name__=='__main__':test()
