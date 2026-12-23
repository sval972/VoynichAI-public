"""Keep every unknown sign as a barrier and score frozen ordered text fragments."""
from collections import Counter,defaultdict
from functools import lru_cache


def fragments(codes, mapping):
    runs=[]
    for i,code in enumerate(codes):
        value=mapping.get(code,"")
        assert isinstance(value,str) and len(value)<=1
        if not value:
            continue
        if runs and runs[-1][1]==i:
            a,_,prev=runs[-1]
            runs[-1]=(a,i+1,prev+value)
        else:
            runs.append((i,i+1,value))
    return runs


def placements(text,run,length):
    a,b,s=run
    return [i for i in range(len(text)-len(s)+1) if (a!=0 or i==0)
            and (b!=length or i+len(s)==len(text)) and text.startswith(s,i)]


def best_match(runs,text,length,audit):
    if not runs:
        return 0
    if audit:
        # Reverse the target and the run order, then solve the suffix recursion directly.
        reverse=[(length-b,length-a,s[::-1]) for a,b,s in reversed(runs)]
        hits=[placements(text[::-1],run,length) for run in reverse]
        @lru_cache(None)
        def solve(j,earliest):
            if j==len(reverse):
                return 0
            k=len(reverse[j][2])
            return max([solve(j+1,earliest)]+[k+solve(j+1,pos+k) for pos in hits[j] if pos>=earliest])
        return solve(0,0)
    # dp[end] gives the largest explained character count ending no later than end.
    dp=[0]*(len(text)+1)
    for run in runs:
        width=len(run[2])
        after=dp.copy()
        for start in placements(text,run,length):
            after[start+width]=max(after[start+width],dp[start]+width)
        for i in range(1,len(after)):
            after[i]=max(after[i],after[i-1])
        dp=after
    return dp[-1]


def score(rows,lists,answers,audit):
    by_page=defaultdict(list)
    for i,(page,codes) in enumerate(rows):
        by_page[page].append(i)
    events={}
    for p,idx in sorted(by_page.items()):
        order=sorted(idx,key=lambda i:(len(answers[i]),i))
        assert len(order)>=2
        # Pair nearest ranks in a two-cycle; for the last three use a three-cycle.
        alternative={}
        while order:
            k=3 if len(order)==3 else 2
            piece,order=order[:k],order[k:]
            for i,j in zip(piece,piece[1:]+piece[:1]):
                assert i!=j
                alternative[i]=j
        for i in idx:
            n=len(rows[i][1])
            runs=lists[i]
            long=[r for r in runs if len(r[2])>=4]
            event=dict(page=p,foil=alternative[i],answer=len(answers[i]),predict=sum(len(s) for a,b,s in runs),
                       long_runs=len(long),long_letters=sum(len(s) for a,b,s in long))
            for tag,j in (("actual",i),("foil",alternative[i])):
                event[tag+"_long"]=best_match(long,answers[j],n,audit)
                event[tag+"_all_compatible"]=bool(runs) and best_match(runs,answers[j],n,audit)==event["predict"]
            events[i]=event
    def combine(kept):
        totals=Counter()
        for e in kept:
            totals.update({k:int(e[k]) for k in ("predict","long_runs","long_letters","answer","actual_long","foil_long",
                                                 "actual_all_compatible","foil_all_compatible")})
        return dict(**totals,lines=len(kept),nonempty=sum(e["predict"]>0 for e in kept),
                    long_pages=len({e["page"] for e in kept if e["long_runs"]}),
                    integrity=totals["actual_long"]/max(1,totals["long_letters"]),
                    foil_integrity=totals["foil_long"]/max(1,totals["long_letters"]),
                    coverage=totals["actual_long"]/max(1,totals["answer"]))
    return dict(events=events,held={str(p):combine([e for e in events.values() if e["page"]%2==p]) for p in (0,1)})


def disputed(rows,keys,answers):
    scores={str(p):Counter() for p in (0,1)}
    for i,(page,codes) in enumerate(rows):
        h=1-page%2
        left,right=keys[h,"PAGE"],keys[h,"LINE"]
        shared={c:left[c] for c in set(left)&set(right) if left[c] and right[c]}
        for a,b,s in fragments(codes,shared):
            t="".join(right[c] for c in codes[a:b])
            if len(s)<4 or s==t:
                continue
            x=bool(placements(answers[i],(a,b,s),len(codes)))
            y=bool(placements(answers[i],(a,b,t),len(codes)))
            scores[str(page%2)][("both" if x and y else "page_only" if x else "line_only" if y else "neither")]+=1
    return scores
