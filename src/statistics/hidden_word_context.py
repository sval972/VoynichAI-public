"""Identify two anonymous word tracks using only context from other physical leaves."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import exp, fsum, log, log1p, log2
import numpy as np


def one_edit(a,b):
    if len(a)>len(b):
        a,b=b,a
    if len(a)==len(b):
        return sum(x!=y for x,y in zip(a,b))<=1
    if len(b)!=len(a)+1:
        return False
    i=next((j for j,(x,y) in enumerate(zip(a,b)) if x!=y),len(a))
    return a[i:]==b[i+1:]


class Fit:
    def __init__(self,books,held):
        self.words=Counter()
        self.docs=Counter()
        self.left=defaultdict(Counter)
        self.right=defaultdict(Counter)
        for (group,side),rows in books.items():
            if group==held:
                continue
            vocab=set()
            for row in rows:
                self.words.update(row)
                vocab.update(row)
                for a,b in zip(row,row[1:]):
                    self.right[a][b]+=1
                    self.left[b][a]+=1
            self.docs.update((w,group) for w in vocab)
        self.leaves=Counter(w for w,g in self.docs)
        self.total=self.words.total()
        self.bag={w:self.left[w]+self.right[w] for w in self.words}
        self.bcount={w:row.total() for w,row in self.bag.items()}
        self.scount=[{w:c[w].total() for w in self.words} for c in (self.left,self.right)]
        self.deletions=defaultdict(set)
        self.masks=defaultdict(set)
        for w in self.words:
            for i in range(len(w)):
                part=w[:i]+w[i+1:]
                self.deletions[part].add(w)
                self.masks[len(w),i,part].add(w)

    def excluded(self,w):
        blocked={w} | self.deletions[w]
        for i in range(len(w)):
            part=w[:i]+w[i+1:]
            if part in self.words:
                blocked.add(part)
            blocked.update(self.masks[len(w),i,part])
        return blocked & self.words.keys()

    def probability(self,w,z,side):
        p0=self.words[z]/self.total
        bag=(self.bag[w][z]+8*p0)/(self.bcount[w]+8)
        counts=(self.left,self.right)[side]
        directed=(counts[w][z]+8*bag)/(self.scount[side][w]+8)
        return bag,directed


def bitprob(logodds):
    return -(max(0.,-logodds)+log1p(exp(-abs(logodds))))/log(2.)


def question(fit,a,b,tracks,blocked,audit):
    if audit:
        assert blocked=={z for z in fit.words if one_edit(z,a) or one_edit(z,b)}
    retained=[[e for e in track if e[1] in fit.words and e[1] not in blocked] for track in tracks]
    if not all(retained):
        return None
    ratios=[[],[]]
    norms={}
    for w in (a,b):
        for side in range(2):
            mass=[fit.probability(w,z,side) for z in sorted(blocked)]
            nums=[1-fsum(p[m] for p in mass) for m in range(2)]
            if audit:
                # Complement by disjoint counts, avoiding cancellation, and directly renormalize.
                allowed_total=fit.total-sum(fit.words[z] for z in blocked)
                q=(fit.bcount[w]-sum(fit.bag[w][z] for z in blocked)+8*allowed_total/fit.total)/(fit.bcount[w]+8)
                c=(fit.left,fit.right)[side][w]
                d=(c.total()-sum(c[z] for z in blocked)+8*q)/(c.total()+8)
                assert max(abs(nums[0]-q),abs(nums[1]-d))<1e-11
            assert min(nums)>0
            norms[w,side]=nums
    for track,(correct,other) in zip(retained,((a,b),(b,a))):
        for side,z in track:
            pc=fit.probability(correct,z,side)
            px=fit.probability(other,z,side)
            for m in range(2):
                one=pc[m]/norms[correct,side][m]
                two=px[m]/norms[other,side][m]
                ratios[m].append(log(one)-log(two))
    odds=[fsum(vals) for vals in ratios]
    if audit:
        def likelihood(track,w,mode):
            terms=[]
            for side,z in track:
                count=(fit.left[w][z]+fit.right[w][z])
                pbag=(count+8*fit.words[z]/fit.total)/(8+fit.left[w].total()+fit.right[w].total())
                c=(fit.left[w],fit.right[w])[side]
                probability=pbag if mode==0 else (c[z]+8*pbag)/(8+c.total())
                terms.append(log(probability/norms[w,side][mode]))
            return fsum(terms)
        for m in range(2):
            truth=likelihood(retained[0],a,m)+likelihood(retained[1],b,m)
            swap=likelihood(retained[0],b,m)+likelihood(retained[1],a,m)
            assert abs(truth-swap-odds[m])<1e-8
    return dict(exposures=[len(t) for t in retained],odds=[round(x,10) for x in odds],
                bits=[round(1+bitprob(x),10) for x in odds],
                credit=[1 if x>1e-10 else 0 if x< -1e-10 else .5 for x in odds])


def face(rows,fit,audit):
    roles=defaultdict(lambda:[0,0,0,0])
    neighbors=defaultdict(list)
    for row in rows:
        for i,w in enumerate(row):
            role=0 if len(row)==1 else 1 if i==0 else 3 if i==len(row)-1 else 2
            roles[w][role]+=1
            if i:
                neighbors[w].append((0,row[i-1]))
            if i+1<len(row):
                neighbors[w].append((1,row[i+1]))
    cells=defaultdict(list)
    for w,r in roles.items():
        if fit.leaves[w]>=2:
            cells[len(w),w[0],w[-1],*r].append(w)
    out=[]
    offered=0
    for cell,ws in sorted(cells.items()):
        ws.sort(key=lambda w:sha256(("E2274/pair/"+w).encode()).digest())
        for a,b in zip(ws[::2],ws[1::2]):
            offered+=1
            rec=question(fit,a,b,[neighbors[a],neighbors[b]],fit.excluded(a)|fit.excluded(b),audit)
            if rec is not None:
                rec["pair_hash"]=sha256(("E2274/"+a+"/"+b).encode()).hexdigest()
                out.append(rec)
    return dict(types=len(roles),available=sum(map(len,cells.values())),offered=offered,eligible=out)


def evaluate(groups,seed):
    panel=[]
    answers=[]
    for g,pages in sorted(groups.items()):
        recs=[r for page in pages for r in page["eligible"]]
        if not recs:
            continue
        answers.extend(recs)
        data=np.array([r["bits"]+r["credit"] for r in recs])
        panel.append(data.mean(axis=0))
    n=len(panel)
    if not n:
        return dict(status="INSUFFICIENT_SUPPORT",groups=0,pairs=0)
    x=np.array(panel)
    comparisons=np.column_stack((x[:,0],x[:,1],x[:,1]-x[:,0],x[:,2]-.5,x[:,3]-.5,x[:,3]-x[:,2]))
    means=comparisons.mean(axis=0)
    omissions=(comparisons.sum(axis=0)-comparisons)/(n-1) if n>1 else comparisons
    lower=np.minimum(means,omissions.min(axis=0))
    rng=np.random.default_rng(seed)
    samples=comparisons[rng.integers(n,size=(2000,n))].mean(axis=1)
    bounds=np.quantile(samples,[.025,.975],axis=0)
    diff=[sum(r["credit"][i]!=.5 for r in answers) for i in (0,1)]
    enough=n>=12 and len(answers)>=150
    success=[bool(enough and diff[i]>=75 and lower[i]>.02 and lower[3+i]>.05 and bounds[0,i]>0) for i in (0,1)]
    direction=bool(success[1] and lower[2]>.02 and lower[5]>.02 and bounds[0,2]>0)
    if not enough:
        status="INSUFFICIENT_SUPPORT"
    elif direction:
        status="DIRECTION_ADDS_RECOVERY"
    elif any(success):
        status="CONTEXT_RECOVERY_ONLY"
    else:
        status="RECOVERY_UNRESOLVED"
    return dict(status=status,groups=n,pairs=len(answers),differential=diff,model_recovery=success,
                means=means.tolist(),omission_minimum=lower.tolist(),interval=bounds.tolist(),
                credits=[sum(r["credit"][i] for r in answers) for i in (0,1)])
