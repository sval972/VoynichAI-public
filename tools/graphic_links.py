"""Q and R. Entirely artificial audit frames, retaining explicit no-link states."""
from fractions import Fraction as F
from itertools import combinations,product
from random import Random
from statistics import mean,pvariance

# A row block contains three portions on either side. Third is unmatched.
good=(0,1,None)
swap=(1,0,None)

def simulate():
    rng=Random(22122601)
    # Shared hard rows: alternate sheets (easy .0, hard .4).
    for arm in ('independent','copy','propagate','difficult'):
        samples=[]
        for book in range(100):
            records=[]
            for sheet in range(10):
                repeated=rng.random()<.2
                for block in range(6):
                    p=.4*(sheet%2) if arm=='difficult' else .2
                    a=rng.random()<p
                    b=rng.random()<p
                    if arm=='copy' and rng.random()<.5:b=a
                    if arm=='propagate':a=b=repeated
                    # non-identity tags are never inherited by copying links
                    A=swap if a else good
                    B=swap if b else good
                    tags=rng.randrange(2),rng.randrange(2)
                    assert A[2] is None and B[2] is None
                    records.append((A==B,A==B==swap,A==swap,tags[0]==tags[1]))
            samples.append([mean(z) for z in zip(*records)])
        print(arm,'agreement, joint error, A error, tag match',*[round(mean(z),5) for z in zip(*samples)])
    assert all(swap[swap[i]]==i and swap[i]!=i for i in (0,1))
    for p in [F(0),F(1,5),F(2,5)]:
        for t in [F(0),F(1,2),F(1)]:
            agree=wrong=0
            for a,b,c in product([0,1],repeat=3):
                mass=([1-p,p][a]*[1-p,p][b]*[1-t,t][c])
                if c:b=a
                agree+=mass*(a==b)
                wrong+=mass*(a==b==1)
            assert agree==t+(1-t)*(p*p+(1-p)**2) and wrong==t*p+(1-t)*p*p

def finite():
    # Existing A calls only, two per block. Error is whether the right endpoint is wrong.
    # Easy correct agreement, easy correct disputed, hard wrong agreement, hard disputed wrong.
    A=(good,good,swap,swap)
    B=(good,swap,swap,good)
    err=[int(x[i]!=i) for x in A for i in (0,1)]
    disp=[j*2+i for j,(x,y) in enumerate(zip(A,B)) for i in (0,1) if x[i]!=y[i]]
    assert sum(err)==4 and sum(err[i] for i in disp)==2
    designs={'uniform':list(combinations(range(8),2)),
             'stratified':list(product(range(4),range(4,8))),
             'disputes':list(combinations(disp,2))}
    for law,panels in designs.items():
        pi=[F(sum(i in z for z in panels),len(panels)) for i in range(8)]
        report=[sum((F(err[i])/pi[i] for i in z),F(0)) for z in panels]
        assert mean(report)==sum(v for p,v in zip(pi,err) if p)
        # A second finite population with identical labels on every observable dispute.
        other=[err[i] if i in disp else 0 for i in range(8)]
        assert sum(other)==2 and all(err[i]==other[i] for i in disp)
        print(law,pi[0],pi[2],len(panels),'E,Var,total-zero',mean(report),pvariance(report),F(report.count(0),len(report)))
    # Same submitted-link graph, missed true links among explicit no-links invisible to link sampling.
    for k in range(5):
        true=[(0,1,2 if j<k else None) for j in range(4)]
        assert all((v[:2]==good[:2]) for v in true)
        missing=[int(v[2]!=None) for v in true]
        assert mean([4*z for z in missing])==k

def budgets():
    # Eight sheets, each with two blocks of two existing A edges; all four share one error.
    # One hard and one easy sheet have disputes, agreement elsewhere. Two hard errors.
    err=[int(i//4 in (4,6)) for i in range(32)]
    challenged=[i for i in range(32) if i//4 in (0,4)]
    assert sum(err)==8 and sum(err[i] for i in challenged)==4
    rng=Random(22122602)
    for name in ('uniform','stratified','disputes','one-sheet','different-sheets'):
        result=[]
        for _ in range(10000):
            if name=='uniform':panel=rng.sample(range(32),4)
            if name=='stratified':panel=rng.sample(range(16),2)+rng.sample(range(16,32),2)
            if name=='disputes':panel=rng.sample(challenged,4)
            if name=='one-sheet':panel=range(4*(j:=rng.randrange(8)),4*j+4)
            if name=='different-sheets':panel=[4*j+rng.randrange(4) for j in rng.sample(range(8),4)]
            result.append((2 if name=='disputes' else 8)*sum(err[i] for i in panel))
        print(name,mean(result),round(pvariance(result),3),result.count(0)/len(result))
if __name__=='__main__':
    simulate()
    finite()
    budgets()
