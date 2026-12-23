"""Read-only unless explicitly building the aggregate. No reader activation."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pen_books import *
import pen_path
from collections import Counter,defaultdict
from statistics import mean,stdev

def interval(x,n):
    p=x/n;z=1.96;h=1+z*z/n;u=(p+z*z/2/n)/h;d=z*(p*(1-p)/n+z*z/(4*n*n))**.5/h
    return [max(0,u-d),min(1,u+d)]
def ratio(S):
    d=[S[j+1][0]-S[j][1] for j in range(7)]
    a,b=sorted(d[:3]+d[4:])[2:4]
    return 2*d[3]/(a+b) if a+b>0 else None
def independently(t,p,r):
    unique=len(t['match'])==1
    if not unique:return p['primary'][0]=='found',False
    h,j=t['match'][0]
    R=t['rows'][h];S=[]
    for a in R['parts'][j:j+8]:
        x=[k%704 for k in a['owner']]
        if not x:return False,False
        S.append([min(x),max(x)+1])
    assert ratio(S)==r['truth']['ratio']
    answer=p['primary']
    if answer[0]!='found':return False,False
    i,W=answer[2]
    assert ratio(W)==r['guess']['ratio']
    track=p['tracks'][i]
    hits=[a for a,row in enumerate(t['rows']) if 2*sum(y-6<=track[x]<=y+6 for x,y in row['track'])>=len(row['track'])]
    ok=hits==[h]
    for (u,v),(a,b) in zip(S,W,strict=True):
        A=set(range(u,v));B=set(range(a,b))
        ok &= 2*len(A&B)>=len(A|B)
    return False,ok

def collect():
    freeze();audit.dpcheck();audit.strips();judge.tests()
    Z={};base=defaultdict(Counter);same=defaultdict(Counter)
    C=world.CONDITIONS
    for j in range(40):
        assert done('challenge',j)
        p,t,y,z,d=paths('challenge',j)
        with np.load(p,allow_pickle=False) as f:
            assert f.files==['X','Y','A','Q']
            a=[f[k] for k in f.files]
        T=read(t);Y=read(y);E=read(z)
        audit.truthcheck(a,T)
        assert enc(judge.grade(a[2],a[3],T,Y))==enc(E)
        for idx,(page,t) in enumerate(zip(a[2],T)):
            c=t['law'];b=t['side']
            base[c].update(judge.grid(pen_path.rows(page,True),t['rows'])[1])
            preds=[]
            for h,v in Y.items():
                R=E[h][c]['pages'][b];a0=v['data'][idx]
                assert independently(t,a0,R)==(R['result']=='false',R['result']=='ok')
                preds.append(a0['primary'])
            if all(p[0]=='found' for p in preds):
                x,y=[p[2][1] for p in preds]
                both=all(E[h][c]['pages'][b]['result']=='ok' for h in E)
                # same apparent center if both estimated inner edges within 2
                near=max(abs(x[3][1]-y[3][1]),abs(x[4][0]-y[4][0]))<=2
                same[c]['both_found']+=1
                same[c]['near']+=int(near)
                same[c]['near_both_right']+=int(near and both)
        for h,v in E.items():
            assert set(v)==set(C)
            for c,r in v.items():
                u=Z.setdefault(h,{}).setdefault(c,dict(pages=Counter(),known=Counter(),grid=Counter(),pairs=Counter(),
                    truth=Counter(),calls=Counter(),side=[0,0],books=[],refused_by_side=[0,0],known_error=Counter(),reversals=0))
                ok=0
                for i,p in enumerate(r['pages']):
                    u['grid'].update(p['grid'])
                    u['pages'][p['result']]+=1
                    u['known'][p['known']]+=1
                    u['refused_by_side'][i]+=int(p['result'] in ('none','ambiguous','untrained'))
                    a=int(p['result']=='ok' if p['n']==1 else p['result']=='false')
                    ok+=a;u['side'][i]+=a
                    if p['result']=='ok':
                        for key in ['center','blank','stroke','ratio']:
                            g,f=p['guess'][key],p['truth'][key]
                            u['known_error'][key+(' invalid' if None in (f,g) else ' equal' if g==f else ' different')]+=1
                a=r['pair'];u['pairs'][a['code']]+=1;u['books'].append(ok/2)
                for k in ('truth','guess'):
                    u['truth' if k=='truth' else 'calls'].update([k1+' '+v for k1,v in a[k].items()])
                t=a['truth']
                u['reversals']+=int({t['ratio'],t['center']}=={'negative','positive'})
                a0,b0=r['pages'];good=False
                if ok==2 and a0['n']==1 and all(p[k]['ratio']!=None for p in [a0,b0] for k in ('truth','guess')):
                    good=(a0['truth']['ratio']-b0['truth']['ratio'])*(a0['guess']['ratio']-b0['guess']['ratio'])>0
                assert good==(a['code']=='correct')
                if h=='A':
                    a1=E['B'][c]['pair']
                    x=a['guess']['ratio'];y=a1['guess']['ratio']
                    if x==y and x in ('positive','negative'):
                        same[c]['direction']+=1
                        same[c]['direction_correct']+=int(a['code']==a1['code']=='correct')
                        same[c]['sign_only_correct']+=int(x==a['truth']['ratio'])
        for h,v in Y.items():
            same[h]['untrained']+=sum(t==0 for t in v['counts'])
            same[h]['training_rows']+=min(v['counts'])
    for h,v in Z.items():
        for c,u in v.items():
            assert sum(u['pages'].values())==80 and sum(u['pairs'].values())==40
            u['se']=stdev(u['books'])/math.sqrt(40)
            a,b=sum(u['side']),u['pairs']['correct']
            negative=c in ('absent','wrong','duplicate')
            strong=not negative and c not in ('same','stretch','scale')
            u['location_pass']=a<=4 if negative else a>=(72 if c=='clean' else 64)
            u['order_pass']=b>=32 if strong else None
            u['wilson']=interval(b,40) if strong else None
            print(h,c,u['side'],u['known']['ok'],b)
    return dict(instruments=Z,straight=base,agreement=same)
if __name__=='__main__':
    assert sys.flags.isolated and sys.dont_write_bytecode and __debug__
    z=collect();p=R/'summary.json'
    if sys.argv[1:]==['build']:put(p,enc(z))
    else:assert sys.argv[1:]==['check']
    assert p.read_bytes()==enc(z)
