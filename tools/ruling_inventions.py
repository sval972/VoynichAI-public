"""Built-in dimensionless books only. No acquisition, file input or training."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import median
import csv
import io
import sys

OUT=Path(__file__).resolve().parents[1]/'reports/ruling'
TOL=(F(1,16),F(1,8),F(1,4))


def distance(y):
    # Receives only one ordered sequence, with no identity, guide or missing-row key.
    h=len(y)//2
    if h<3 or len(y)-h<3 or any(x>=z for x,z in zip(y,y[1:])):
        return None
    gaps=[z-x for x,z in zip(y,y[1:])]
    pitch=median(gaps[:h-1])
    if pitch<=0:
        return None
    def deviation(x):
        u=(x-y[0])/pitch
        lower=u//1
        idx=lower+int(u-lower>F(1,2))
        return abs(u-idx)
    return pitch,max(abs(v/pitch-1) for v in gaps[h-1:]),max(map(deviation,y[h:]))


def calls(view):
    e,s,b=view
    joint='-' if '-' in (e,s) else '?' if '?' in (e,s) else '+'
    return s,joint,b


def surfaces(family,bend,lost):
    out=[]
    for side in (0,1):
        seq=[]
        for i in range(10):
            if lost and i in (2,7):
                continue
            y=F(i)+3*side+(F(i*i,200) if bend else 0)
            if family in (4,7):
                y+=int(i>=5)
            if family in (5,6):
                y+=F(max(0,i-4),16 if family==5 else 4)
            if family==8:
                y+=F(1,3)
            seq.append(y)
        out.append(tuple(seq))
    return tuple(out)


def d_cases():
    # Truth keys listed separately from the regularity calculations.
    truth={'fixed':{1,4,8},'prepared':{1,2,4,8},'aligned':{1,2,4}}
    for family,bend,lost in product(range(1,9),range(2),range(2)):
        views=surfaces(family,bend,lost)
        scores=[distance(v) for v in views]
        assert scores[0]==scores[1] and None not in scores
        pitch,gap,grid=scores[0]
        ident=f'D{family}-{bend}{lost}'
        obs=sum(map(len,views))
        yield ident,obs,lost,pitch,gap,grid,{k:family in v for k,v in truth.items()}


VIEWS=('+++','++-','-++','-+-','?++','+?+','???','+-+',
       '+++','-+-','--+','---','?++','-??')


def e_cases():
    for i,v in enumerate(VIEWS,1):
        result=calls(v)
        yield f'E{i}',(12 if i<=8 else {9:36,12:24}.get(i,6)),('?' in v or i==8),result,i<=8


def ratio(n,d):
    return str(F(n,d)) if d else 'NA'


def cells(records,weighted):
    # rows are id, label, prediction, size, damaged
    totals=[0]*6
    for _,truth,decision,size,_ in records:
        totals[(0 if truth else 3)+'+-?'.index(decision)]+=size if weighted else 1
    tp,fn,u,fp,tn,v=totals
    P,N=tp+fn+u,fp+tn+v
    A=tp+fn+fp+tn
    return [*totals,P,N,tp+fn,fp+tn,ratio(A,P+N),
            ratio(fn,P),ratio(fn+u,P),ratio(fn,tp+fn),
            ratio(fp,N),ratio(fp+v,N),ratio(fp,fp+tn),
            ratio(fp+fn,P+N),ratio(fp+fn+u+v,P+N)]


def scenarios(records):
    yield 'full',records
    yield 'preserved',[r for r in records if not r[-1]]
    # Repeated reports are deliberately counted incorrectly in this sensitivity.
    yield 'two_extra_reports',records+records[:1]*2
    for j,r in enumerate(records):
        yield 'drop_'+r[0],records[:j]+records[j+1:]


def exports():
    scores=io.StringIO()
    ws=csv.writer(scores,lineterminator='\n')
    ws.writerow('book rows damaged pitch gap grid edge trace regular fixed prepared aligned'.split())
    panels={}
    for key,n,damaged,pitch,gap,grid,truth in d_cases():
        ws.writerow([key,n,int(damaged),pitch,gap,grid,'','','',*map(int,truth.values())])
        for tol,(name,val),(label,yes) in product(TOL,[('gap',gap),('grid',grid)],truth.items()):
            panels.setdefault(('D',name,tol,label),[]).append((key,yes,'+' if val<=tol else '-',n,damaged))
    for j,(key,n,damaged,pred,yes) in enumerate(e_cases()):
        ws.writerow([key,n,int(damaged),'','','',*VIEWS[j],int(yes),int(yes),''])
        for name,y in zip(('surface','corroboration','regular'),pred):
            panels.setdefault(('E',name,'','earlier_fixed'),[]).append((key,yes,y,n,damaged))
    out=io.StringIO()
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow(('case rule tolerance target weight scenario TP FN unknown_P FP TN unknown_N P N called_P called_N '
                     'coverage miss_lo miss_hi miss_called false_lo false_hi false_called error_lo error_hi').split())
    for tag,records in panels.items():
        for scene,sub in scenarios(records):
            for weight in (False,True):
                writer.writerow([*tag,'row' if weight else 'book',scene,*cells(sub,weight)])
    return {'books.csv':scores.getvalue(),'checks.csv':out.getvalue()}


def tests():
    assert distance([]) is None and distance(list(range(5))) is None
    assert distance([0,1,1,3,4,5]) is None and distance([6,5,4,3,2,1]) is None
    assert distance(tuple(map(F,(0,2,4,6,10,12))))==(2,1,0)
    assert distance(tuple(map(F,(0,2,4,6,9,12))))==(2,F(1,2),F(1,2))
    assert distance(tuple(map(F,(0,1,3,4,5,6))))[0]==F(3,2)
    for b,m in product((0,1),repeat=2):
        views=[surfaces(i,b,m) for i in range(1,9)]
        assert views[0]==views[1]==views[2] and views[3]==views[6]
        assert all(z-x==F(1,3) for x,z in zip(views[0][0],views[7][0]))
        assert distance(views[0][0])==distance(views[7][0])
        for view in views:
            for y in view:
                assert len(y)==10-2*m
                p,g,r=distance(y)
                assert distance([7*x-53 for x in y])==(7*p,g,r)
                h=len(y)//2
                # Independent explicit median and nearest progression search.
                dg=sorted([y[i]-y[i-1] for i in range(1,h)])
                assert p==(dg[(h-2)//2]+dg[(h-1)//2])/2
                assert g==max(abs(y[i]-y[i-1]-p) for i in range(h,len(y)))/p
                assert r==max(min(abs(x-y[0]-p*j) for j in range(25)) for x in y[h:])/p
                assert distance(y[:-1]+(y[-1]+1000,))[0]==p
        if not b and m:
            assert views[0][0]==(0,1,3,4,5,6,8,9)
            assert distance(views[0][0])==(1,1,0)
    assert distance(surfaces(5,0,0)[0])==(1,F(1,16),F(5,16))
    assert calls(VIEWS[0])==calls(VIEWS[8]) and calls('??-')==('?','?','-')
    assert calls('-??')==('?','-','?')
    assert cells([],False)[10:]==['NA']*9
    for size in range(1,5):
        for pairs in product(list(product((False,True),'+-?')),repeat=size):
            r=[(i,y,z,i+1,False) for i,(y,z) in enumerate(pairs)]
            for weighted in (False,True):
                tab=cells(r,weighted)
                assert sum(tab[:6])==sum((i+1 if weighted else 1) for i in range(size))
                for truth,index in [(True,11),(False,14),(None,17)]:
                    subset=[(y,z,i+1 if weighted else 1) for i,y,z,_,_ in r if truth is None or y==truth]
                    if not subset:
                        assert tab[index:index+2]==['NA','NA']
                        continue
                    vals=[]
                    for choices in product('+-',repeat=sum(z=='?' for y,z,w in subset)):
                        answers=iter(choices)
                        err=sum(w for y,z,w in subset if ((next(answers) if z=='?' else z)=='+')!=y)
                        vals.append(F(err,sum(w for _,_,w in subset)))
                    assert [str(min(vals)),str(max(vals))]==tab[index:index+2]
    for overlap,expected in [(True,2),(False,0)]:
        a={0,1}
        b={0,1} if overlap else {2,3}
        assert len(a&b)==expected and len(a)*len(b)/4==1
    e=list(e_cases())
    assert len(e)==14 and len(list(d_cases()))==32
    assert cells([(i,y,t[0],n,d) for i,n,d,t,y in e],False)[:6]==[5,1,2,3,2,1]


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('checks required')
    tests()
    for name,artifact in exports().items():
        if sys.argv[1:]==['--save']:
            (OUT/name).write_bytes(artifact.encode('ascii'))
        else:
            assert (OUT/name).read_text()==artifact
    print('inventions, exact distances, enumerated completion bounds and tables OK')
