"""Two word-return laws coupled to identical first-introduction times and spellings."""
from collections import Counter,defaultdict
from math import exp,fsum,log,log1p,log2
from random import Random
from src.statistics import leaf_word_generation as marks
from src.statistics.open_mark_complement import ConditionalMarks

HALF=(8.,32.,128.)
RATES=tuple(2**(-1/h) for h in HALF)
OCCUPANCY=tuple((theta,d) for theta in (2.,16.,64.) for d in (0.,.5,.8))
DONOR_WEIGHT=sum(marks.STRENGTHS)/len(marks.STRENGTHS)


def mark_prob(base,donor,w):
    ps,pi,ds,di,scale=marks.components(base,donor,w)
    return ((1-DONOR_WEIGHT)*ps+DONOR_WEIGHT*ds)*((1-DONOR_WEIGHT*scale)*pi+DONOR_WEIGHT*scale*di)


def draw_mark(base,donor,rng):
    s=marks.SHAPE(rng.choice(donor.words)) if rng.random()<DONOR_WEIGHT else base.draw_shape(rng)
    choices=donor.by_shape.get(s,())
    if choices and rng.random()<DONOR_WEIGHT*len(choices)/(len(choices)+4):
        return rng.choice(choices)
    return base.draw_interior(s,rng)


def ordered_rows(ledger,profile,leaves,v):
    # Temporal order is explicit for this study, unlike an exchangeable page model.
    rows={(g,side):[] for g in leaves for side in ("r","v")}
    if v=="FG_FSG":
        source=((r["group"],*r["key"],r) for r in ledger if r["disposition"]=="ACCEPT")
    else:
        source=((r["group"],r["page"],r["locus"],r) for r in profile["views"][v]["frames"])
    for g,p,k,r in source:
        if g not in leaves or p not in (g+"r",g+"v") or (p,k)==marks.parent.MASKED:continue
        suf=k.rsplit(".",1)[1]
        if not suf.isascii() or not suf.isdigit():raise ValueError("unorderable literal locus")
        rows[g,p[-1]].append((int(suf),r["words"] if v=="FG_FSG" else r["text"].split(" ")))
    gaps={}
    for key,vals in rows.items():
        vals.sort(key=lambda item:item[0])
        ids=[i for i,_ in vals]
        assert len(set(ids))==len(ids)
        gaps[key]=sum(j-i-1 for i,j in zip(ids,ids[1:]))
        rows[key]=[ws for _,ws in vals]
        assert {w for _,ws in vals for w in ws}==leaves[key[0]][1+int(key[1]=="v")]
    return rows,gaps


def score(words,base,donor,audit):
    newest=common=static=used=0.
    tag_bits=[0.]*len(OCCUPANCY)
    ratios=[0.]*len(HALF)
    seen=Counter()
    positions=defaultdict(list)
    last_values={}
    informative=close=returns=0
    for n,w in enumerate(words):
        q=mark_prob(base,donor,w)
        static+=log2(q)
        fresh=w not in seen
        for j,(theta,d) in enumerate(OCCUPANCY):
            p=(theta+d*len(seen))/(theta+n)
            tag_bits[j]+=log2(p if fresh else 1-p)
        if fresh:
            assert 0<=used<1 and used+q<1+1e-12
            newest+=log2(q/(1-used))
            used+=q
            history=[1.]*len(HALF)
        else:
            returns+=1
            if len(seen)>1:informative+=1
            latest=positions[w][-1]
            close+=n-latest<=8
            pf=seen[w]/n
            common+=log2(pf)
            history=[]
            for j,r in enumerate(RATES):
                mass=last_values[w][j]*r**(n-1-latest)
                total=(1-r**n)/(1-r)
                prob=mass/total
                if audit:
                    direct=fsum(r**(n-1-t) for t in positions[w])/total
                    assert abs(prob-direct)<1e-11
                ratios[j]+=log2(prob/pf)
                history.append(1+mass*r)
        positions[w].append(n)
        last_values[w]=history;seen[w]+=1
    schedule=marks.log_mean_power(tag_bits)
    base_gain=common+newest+schedule-static
    gain=marks.log_mean_power(ratios)
    return dict(words=len(words),distinct=len(seen),returns=returns,informative=informative,near=close,
                frequency_gain_bits=base_gain,recency_gain_bits=gain,individual_half_life_bits=ratios,
                count_bits=-(common+newest+schedule),static_bits=-static)


def innovations(n,base,donor,rng):
    theta,d=rng.choice(OCCUPANCY)
    seen=set()
    plan=[]
    for j in range(n):
        if rng.random()<(theta+d*len(seen))/(theta+j):
            for _ in range(32):
                w=draw_mark(base,donor,rng)
                if w not in seen:break
            else:
                if not hasattr(donor,"new_mark_sampler"):
                    donor.new_mark_sampler=ConditionalMarks(base,donor,DONOR_WEIGHT,mark_prob)
                assert donor.new_mark_sampler.base is base
                w=donor.new_mark_sampler.draw(seen,rng)
                assert w not in seen
            seen.add(w);plan.append(w)
        else:plan.append(None)
    return plan


def realize(plan,recency,rng):
    words=[]
    r=rng.choice(RATES) if recency else None
    for n,w in enumerate(plan):
        if w is None:
            if recency:
                age=int(log1p(-rng.random()*(1-r**n))/log(r))
                w=words[-1-min(n-1,age)]
            else:w=words[rng.randrange(n)]
        words.append(w)
    return words


def labels_and_close(words):
    seen={}
    near=0
    plan=[]
    for n,w in enumerate(words):
        if w in seen:
            near+=n-seen[w]<=8
            plan.append(None)
        else:plan.append(w)
        seen[w]=n
    return plan,near


def conditional(words,seed,draws=999):
    """Uniform conditional repeat rearrangements given release slots and final counts."""
    frequency=Counter(words)
    plan,observed=labels_and_close(words)
    ready={w:[w]*(n-1) for w,n in frequency.items()}
    rng=Random(seed)
    null=[]
    for _ in range(draws):
        pool=[]
        last={}
        near=0
        for n,w in enumerate(plan):
            if w is not None:
                pool.extend(ready[w])
            else:
                choice=rng.randrange(len(pool))
                w=pool[choice]
                pool[choice]=pool[-1];pool.pop()
                near+=n-last[w]<=8
            last[w]=n
        assert not pool
        null.append(near)
    return observed,null
