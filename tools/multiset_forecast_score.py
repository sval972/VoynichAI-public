"""Two fixed exact-order forecasts. Inputs are opaque within-view identities."""
from collections import Counter,defaultdict
from fractions import Fraction
from math import comb


def unique_mode(counts):
    leaders=[k for k,v in counts.items() if v==max(counts.values())]
    return leaders[0] if len(leaders)==1 else None


def learn(frame,orders):
    by=defaultdict(Counter)
    for b,s,addr,r in frame["training"]:
        by[b,r][orders[tuple(addr)]]+=1
    result=[]
    for b,s,addr,r,m,n in frame["panel"]:
        role=by[b,r]
        pool=role+by[b,1-r]
        assert role.total()==m and pool.total()==m+n
        result.append(dict(addr=addr,sheet=s,role=r,role_call=unique_mode(role),pool_call=unique_mode(pool),
                           fit=dict(pool),role_fit=dict(role)))
    return result


def summarize(cases):
    count=Counter()
    for x in cases:
        y=x["answer"];a=x["role_call"];b=x["pool_call"]
        fit=x["fit"]
        count["cases"]+=1
        for name,call in (("role",a),("pool",b)):
            count[name+"_called"]+=call is not None
            count[name+"_hit"]+=call==y
        count["distinct_unique_calls"]+=a is not None and b is not None and a!=b
        count["pool_has_minority"]+=b is not None and any(v<fit[b] for v in fit.values())
        count["role_calls_fitted_minority"]+=b is not None and a in fit and fit[a]<fit[b]
        count["held_is_fitted_minority"]+=b is not None and y in fit and fit[y]<fit[b]
        count["held_order_unseen"]+=y not in fit
        count["minority_recovered"]+=a==y and b is not None and fit[y]<fit[b]
        for name,call,other in (("role",a,b),("pool",b,a)):
            count[name+"_win_unique"]+=call==y and other is not None and other!=y
            count[name+"_win_abstention"]+=call==y and other is None
    u=count["role_hit"]-sum(x["role_call"]==x["pool_call"]==x["answer"] for x in cases)
    d=count["role_win_unique"]+count["role_win_abstention"]+count["pool_win_unique"]+count["pool_win_abstention"]
    p=Fraction(sum(comb(d,j) for j in range(u,d+1)),2**d)
    return dict(counts=dict(count),discordant=d,p=[p.numerator,p.denominator],
                advance=(20*p<=1 and count["minority_recovered"]>0))


def independent(frame,training,held):
    """Direct row scan, ordered rankings, complement of the lower binomial tail."""
    rows=[]; u=v=small=0
    for key,s,addr,role,m,n in frame["panel"]:
        data=[(training[tuple(site)],r) for k,_,site,r in frame["training"] if k==key]
        def rank(vals):
            counts={x:vals.count(x) for x in set(vals)}
            ordered=sorted(counts,key=counts.get,reverse=True)
            win=ordered[0] if len(ordered)==1 or counts[ordered[0]]>counts[ordered[1]] else None
            return win,counts
        a,sub=rank([x for x,r in data if r==role])
        b,allcounts=rank([x for x,r in data])
        assert len(data)==m+n and sum(sub.values())==m
        y=held[tuple(addr)]
        rows.append(dict(addr=addr,sheet=s,role=role,role_call=a,pool_call=b,fit=allcounts,role_fit=sub,answer=y))
        u+=a==y and b!=y
        v+=b==y and a!=y
        small+=b is not None and a==y and 0<allcounts[y]<allcounts[b]
    n=u+v
    p=1-sum((Fraction(comb(n,j),2**n) for j in range(u)),Fraction())
    def num(pred):return sum(bool(pred(x)) for x in rows)
    counts={"cases":len(rows),"distinct_unique_calls":num(lambda x:None not in (x["role_call"],x["pool_call"]) and x["role_call"]!=x["pool_call"]),
            "pool_has_minority":num(lambda x:x["pool_call"] is not None and min(x["fit"].values())<max(x["fit"].values())),
            "role_calls_fitted_minority":num(lambda x:x["pool_call"] is not None and 0<x["fit"].get(x["role_call"],0)<max(x["fit"].values())),
            "held_is_fitted_minority":num(lambda x:x["pool_call"] is not None and 0<x["fit"].get(x["answer"],0)<max(x["fit"].values())),
            "held_order_unseen":num(lambda x:x["answer"] not in x["fit"]),"minority_recovered":small}
    for name,other in (("role","pool"),("pool","role")):
        k=name+"_call";j=other+"_call"
        counts[name+"_called"]=num(lambda x:x[k] is not None)
        counts[name+"_hit"]=num(lambda x:x[k]==x["answer"])
        counts[name+"_win_unique"]=num(lambda x:x[k]==x["answer"] and x[j] not in (x["answer"],None))
        counts[name+"_win_abstention"]=num(lambda x:x[k]==x["answer"] and x[j] is None)
    return rows,dict(counts=counts,discordant=n,p=[p.numerator,p.denominator],advance=(p<=Fraction(1,20) and small>0))


def fixtures():
    from itertools import product
    trials=0
    for vals in product("abc",repeat=5):
        f=dict(training=[("k","fit",(i,0),int(i>1)) for i in range(5)],panel=[("k","hold",(6,0),0,2,3)])
        tr={(i,0):x for i,x in enumerate(vals)}
        for y in "abcz":
            x=learn(f,tr)[0];x["answer"]=y
            rows,report=independent(f,tr,{(6,0):y})
            assert rows==[x] and report==summarize([x])
            trials+=1
    good=dict(addr=[],sheet="",role=0,role_call="a",pool_call="b",fit={"a":1,"b":2},role_fit={"a":1},answer="a")
    assert summarize([good]*5)["advance"] and not summarize([good]*4)["advance"]
    assert not summarize([dict(good,pool_call=None)]*22)["advance"]
    return trials

if __name__=="__main__":print(fixtures(),"exhaustive scoring cases passed")
