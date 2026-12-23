"""Owned exact controls for a nonhomogeneous fixed-marginal boundary bound."""
from fractions import Fraction as F
from itertools import product
from math import comb, prod
from pathlib import Path
from hashlib import sha256
import json, sys, time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.E1539_math import parts, kernel, multiply, upper
from tools.E1519_cost import working_set


def check():
    start=time.monotonic(); counts=dict(matrix_entries=0,schedules=0,exact_tails=0,alternating_prefixes=0,mixtures=0)
    def guard():
        assert time.monotonic()-start<90,'OWNED_TIME_CAP'
        assert working_set()<256*1024**2,'OWNED_MEMORY_CAP'
    flags=[0,1,2,3]
    for raw in ([4,1,1,4],[1,4,4,1],[1,1,1,1]):
        B=[F(x,sum(raw)) for x in raw]; p=parts(B,flags)
        assert abs(p['L']*p['c'])<=1
        for N in range(2,7):
            # An invented finite control menu, not a native parameter search.
            schedules=list(product((F(),F(1,2),F(1)),repeat=N-1))
            values=[]
            for fractions in schedules:
                guard(); lambdas=[v*p['L'] for v in fractions]; Ks=[kernel(B,flags,v) for v in lambdas]
                for K in Ks:
                    assert all(sum(row)==1 and min(row)>=0 for row in K)
                    assert all(sum(B[i]*K[i][j] for i in range(4))==B[j] for j in range(4))
                observed=F(); S=F()
                for i in range(N-1):
                    P=None; prefix=F()
                    for j in range(i+1,N):
                        P=Ks[j-1] if P is None else multiply(P,Ks[j-1])
                        beta=prod(lambdas[i:j])*p['c']**(j-i-1)
                        for u,v in product(range(4),repeat=2):
                            assert P[u][v]==B[v]*(1+beta*((flags[u]>>1)-p['a'])*((flags[v]&1)-p['b']))
                            counts['matrix_entries']+=1
                        actual=sum(B[u]*P[u][u] for u in range(4))
                        assert actual==p['R0']+p['H']*beta
                        observed+=actual; S+=beta; prefix+=beta
                        if p['c']<=0:
                            assert 0<=prefix<=lambdas[i]
                            counts['alternating_prefixes']+=1
                assert S>=0 and observed/comb(N,2)<=upper(N,p)
                if N<=4:
                    exact=F()
                    for ids in product(range(4),repeat=N):
                        guard(); probability=B[ids[0]]*prod(Ks[j][ids[j]][ids[j+1]] for j in range(N-1))
                        exact+=probability*sum(ids[i]==ids[j] for i in range(N) for j in range(i+1,N))
                        counts['exact_tails']+=1
                    assert exact==observed
                values.append(observed/comb(N,2));counts['schedules']+=1
            # A convex exogenous mixture cannot evade a common ceiling.
            weights=[F(k+1,sum(range(1,len(values)+1))) for k in range(len(values))]
            assert sum(weights)==1 and sum(w*v for w,v in zip(weights,values))<=upper(N,p)
            counts['mixtures']+=1
    # Same flags do not mean identical words: preserve duplicate-flag IDs.
    flags8=[0,1,2,3]*2;B8=[F(1,8)]*8;p8=parts(B8,flags8)
    memory=[[F(3,4)*int(i==j)+F(1,4)*B8[j] for j in range(8)] for i in range(8)]
    assert all(sum(B8[i]*memory[i][j] for i in range(8))==B8[j] for j in range(8))
    memory_repeat=sum(B8[i]*memory[i][i] for i in range(8))
    assert memory_repeat>upper(2,p8)
    # Arbitrary starts ARE outside: independent future B, deterministic W0.
    B=[F(7,10),F(1,10),F(1,10),F(1,10)];p=parts(B,[0,1,2,3])
    assert B[0]>upper(2,p)
    return dict(status='POSITION_VARYING_BOUND_SAME',source_payload_reads=0,counts=counts,seconds=time.monotonic()-start,
                proof='Rank-one product plus decreasing alternating partial sums; finite controls are not a continuum proof',
                same_bound=True,stationary_identity_memory_exceeds_bound=True,arbitrary_initial_law_outside=True,
                native_result='No new measurement; authored E1539 cohort-only conclusion inherited with all its sensitivity limits')


if __name__=='__main__':
    out=ROOT/'results/E1541';out.mkdir(exist_ok=True)
    marker=out/'owned_started.json'
    with marker.open('x',encoding='utf8') as f:
        json.dump({'source_payload_reads':0,'code_sha256':sha256(Path(__file__).read_bytes()).hexdigest()},f,indent=2)
    try:
        result=check();encoded=json.dumps(result,indent=2)+'\n';assert len(encoded.encode())<1024**2
        with (out/'owned_qualification.json').open('x',encoding='utf8') as f:f.write(encoded)
        print(encoded)
    except BaseException as e:
        with (out/'owned_original_failure.json').open('x',encoding='utf8') as f:
            json.dump(dict(status='PARKED_OWNED_FAILURE',error_type=type(e).__name__,error=str(e),source_payload_reads=0,no_rerun=True),f,indent=2)
        raise
