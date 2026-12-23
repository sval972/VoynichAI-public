"""Run without data. Exercise separate enrollment, both directions, weighting and support."""
import sys
from pathlib import Path
from dataclasses import replace
from itertools import product
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paragraph_distance_cases as q
from paragraph_distance_cases import p,s,a

def check():
    candidates=[''.join(l) for k in range(5) for l in product('ab',repeat=k)]
    for x,y in product(candidates,repeat=2):
        assert s.neighbor(x,y)==a.edit(x,y)
    layout=[]
    bank={}
    for h,n in [('A',3),('B',1)]:
        for j in range(n):
            for m in range(4):
                page=f'{h}{j}/{m}'
                for i in range(5):
                    same=(i==0)==(m>=2)
                    ids=(1,2,4) if i==2 else (1,3)
                    x=p.Row('IT',page,h,'t',i,6,ids,i==m+1,i==m,('b',),True,'+',i,0)
                    bank['IT',x.key]=('ab','ab','b') if i==2 else (('ab','b') if same and h=='A' else ('ac','bc'))
                    layout.append(x)
    z=q.analyze(layout,bank)
    r=z['exact']
    assert r['means']==[250]*3 and r['token_pooled']['delta']==375 and not r['call']
    assert r['drop']['A']==[0]*3 and r['drop']['B']==[500]*3
    assert q.analyze(layout[::-1],bank)==z
    # Both classes present but each sheet carries a different direction.
    sparse=[x for x in layout if (x.sheet=='A')==(int(x.page[-1])<2)]
    r=q.analyze(sparse,bank)['exact']
    assert r['undefined']==2 and r['ranges'][2][0]<4000 and not r['call']
    one=[x for x in sparse if x.sheet=='A']
    assert q.analyze(one,bank)['exact']['means']==[None,500,None]
    assert not q.analyze(one[:4],bank)['exact']['call']
    for arm in q.ARMS:
        z=q.generate(arm,0,layout)
        alt=[replace(x,view='ZL') for x in layout]
        assert q.generate(arm,0,alt)=={('ZL',k):v for (_,k),v in z.items()}
        masked=[replace(x,ids=x.ids[1:]) for x in layout]
        assert q.generate(arm,0,masked)=={k:v[1:] for k,v in z.items()}
        if arm in ['copy','drift']:
            assert z==q.generate(arm,0,[replace(x,opening=False,end=False) for x in layout])
        q.analyze(layout,z,short=True)
    recipe={'C':[list('LabcdefR'*3+'S'),list('LbbccddR'*2)],'D':[list('LbbccddR'),list('LbbccddR'*4)]}
    g,b=q.cook(recipe,False)
    r,c=q.cook(recipe,True)
    assert b==c and g[3].n==1 and not b['R',g[3].key]
    assert {x.key for x in g if x.end}=={('C',4),('C',6),('D',1),('D',5)}
    assert {x.key for x in r if x.end}=={('C',5),('C',6),('D',2),('D',5)}
    # The singleton in row four is geometry only around row three, but scored around row four.
    assert [t[2].key for t in p.scan(g)[0]]==[('C',3),('D',3)]
    q.analyze(g,b)
    q.analyze(r,c)
    print('961 string pairs, repetitions, 4 joins, masks, uneven sheets, omissions, shared draws, empty directions and recipe shifts passed')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit(2)
    check()
