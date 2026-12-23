import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
from opens_G import score,makeX,forecast
from opens_auditG import fake,audit
import numpy as np
def fixture():
    ratio=lambda z,m:F(2*m*z[0]+1,2*m*z[1]+1)
    # Repeated training corpus, same proportions.
    a,b=(1,0),(4,1)
    assert ratio(a,1)==ratio(b,1) and ratio(a,2)>ratio(b,2)
    # Strict reversal at constant empirical rates.
    a,b=(1,0),(5,1)
    assert ratio(a,1)<ratio(b,1) and ratio(a,2)>ratio(b,2)
    # Two training sites in one eligible pair, plus five unmatched sites on line one.
    T=[dict(q='train',shape=[2,0]) for i in range(7)]+[dict(q='test',shape=[2,0])]*2
    X=['*a','*b','*b','*b','*b','*b','*b','*a','*b'];l=np.array([[0,1,0,0,0,0,0,0,1]])
    def result(ids):
        v=forecast([T[i] for i in ids],[X[i] for i in ids],l[:,ids])[0]
        return np.sign(v[0,-2]-v[0,-1])
    assert result([0,1,7,8])==1 and result(range(9))==-1
    # U and V opening layouts have probabilities .9 and .1 of A on either row.
    # U has 9:1 opportunities and V has 1:9. One matched pair per held opening.
    p=F(9,10);a=p*9+1-p;b=p+9*(1-p)
    assert a==F(41,5) and b==F(9,5)
    def role(x,y):return x*(1-y)+(x*y+(1-x)*(1-y))/2
    assert role(p,p)==role(1-p,1-p)==F(1,2)
    assert role(p,1-p)==F(9,10)
    # Select on agreement and compare the empirical credit under identical distributions.
    x=[(a,b) for a,b in itertools.product([0,1],repeat=2)]
    assert mean((1+a-b)/2 for a,b in x)==.5
    assert mean((1+a-b)/2 for a,b in x if a>=b)==2/3
    assert mean([1,0])==.5 and mean([1,1,0])==2/3
def run():
    check('lockG');V=get('maskG');out={}
    for p in [60,75,90]:
        R=[]
        for k in range(40):
            name='curve'+str(p)+'_'+str(k)
            if not (D/(name+'.json')).exists():
                put(name,{w:score(g,makeX(g,'plant',k,p/100,'H2'),('H2',k)) for w,g in V.items()})
            z=get(name)
            for w,g in V.items():audit(g,fake(g['T'],'plant',k,p,'H2'),z[w],('H2',k))
            R.append(z)
        a={}
        for x in [*W,'joint']:
            u=W if x=='joint' else [x];k=sum(all(v[w]['hit'] for w in u) for v in R)
            a[x]=[k,wilson(k),[mean(float(F(v[w]['main'])) for v in R) for w in u]]
        print(p,a,flush=True);out[p]=a
    put('growth',out)
if __name__=='__main__':
    safe();fixture()
    if sys.argv[1:]==['run']:run()
    else:assert sys.argv[1:]==['test']
