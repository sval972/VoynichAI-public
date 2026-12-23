"""Read-only Q-Z consistency checks. No collection, held generation or native grade."""
import sys,itertools,math,json,re,hashlib
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import length_stock as f
from length_audit import enum
from length_wrap import REG,MODES
from move_coincidence import LAWS
def verify():
    assert f.bind()==f.read('pins')
    for path in f.D.glob('*.md'):
        for k in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
            if not k.startswith('https://'):assert (f.D/k).is_file(),k
    out=f.read('common')
    for k,s in out['summary'].items():
        for name in ['split','quality','role','band']:
            assert [sum(v[i] for v in s[name].values()) for i in range(2)]==s['total'][:2]
    for k in REG:
        trial=list(map(json.loads,(f.D/('wrap-'+k+'.json')).read_text().splitlines()))
        assert len(trial)==40
        for book in trial:
            assert set(book)==set(MODES)
            for a in book.values():
                v=a['values']
                assert len(v)==6 and all(a['classes']) and max(map(abs,v))<=1
                assert a['pos']==(v[-1]>=.05 and min(v)>0)
                assert a['neg']==(v[-1]<=-.05 and max(v)<0)
    for k in ('paired','independent'):
        z=f.read('choice-'+k)
        for w in f.W:
            a=z[w];T=a['tables']
            assert len(T)==13 and len(a['calls'])==3
            for i,c in enumerate(a['calls']):
                assert len(c)==40
                for j,v in enumerate(c):
                    assert v==all((y['stat'][i][j]>=.05 if g=='all' else y['stat'][i][j]>0) for g,y in T.items())
    for k in LAWS:
        cases=list(map(json.loads,(f.D/('moves-'+k+'.jsonl')).read_text().splitlines()))
        assert len(cases)==40
        for b in cases:
            assert len(b['sheets'])==8 and b['links']==sum(r['stats']['links'] for r in b['sheets'])
            for i,r in enumerate(b['null']):
                assert r['tail'][1]==math.prod(z['null'][i]['tail'][1] for z in b['sheets'])
                assert math.isclose(r['mean'],sum(z['null'][i]['mean'] for z in b['sheets']))
            for a in [b,*b['sheets']]:
                for r in a['null']:
                    x,y=r['tail'];assert 0<x<=y and x/y==r['p'] and (x*20<=y)==r['alert']
    # Direct grouping of per-offer probabilities on the same curve for all four.
    P=f.read('position')
    for w,t in f.read('frame').items():
        R=t['rows'];E,_=enum(R)
        def value(a,c):
            d=min(c,R[a]['m']-c)
            steps=d-4-int(d>=53)-int(d>=54)
            return F(9,10)-F(16,1000)*steps
        for name in ['all','out20']:
            bins=defaultdict(lambda:defaultdict(list))
            for (a,c),(b,d) in E:
                if name=='out20' and any(R[i]['h'].startswith('q20-') for i in [a,b]):continue
                bins[R[a]['classes'][c-4]][tuple(R[a]['stratum'])].append(value(a,c)-value(b,d))
            mean=sum(sum(sum(z)/len(z) for z in group.values())/len(group) for group in bins.values())/len(bins)
            assert mean==F(4,5)*F(P[w+name+'end']['values']['smooth']['maximum'][0]) and mean>F(1,20)
            print(w,name,float(mean))
    print('receipts consistent')
if __name__=='__main__':
    f.safe();verify()
