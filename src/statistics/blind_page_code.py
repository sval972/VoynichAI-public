"""Infer hidden page correspondence before learning a sign code from anonymous bags."""
from collections import Counter,defaultdict
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import rankdata
from src.statistics import bag_reading_code as bags

MODELS=("TRUE_PAGE","BLIND_GRAPH","VOLUME","WRONG_PAGE","TOTAL")


def describe(pages):
    vocab=sorted(set().union(*pages))
    counts=np.array([[p.get(w,0) for w in vocab] for p in pages],dtype=float)
    total=counts.sum(axis=1)
    types=(counts>0).sum(axis=1)
    size=np.column_stack([total,types,(counts==1).sum(axis=1)/types])
    idf=np.log1p(len(pages)/(1+(counts>0).sum(axis=0)))
    weighted=counts*idf
    normalized=weighted/np.linalg.norm(weighted,axis=1)[:,None]
    sim=np.round(normalized@normalized.T,12)
    mask=~np.eye(len(pages),dtype=bool)
    neighbors=sim[mask].reshape(len(pages),len(pages)-1)
    profile=np.quantile(neighbors,[.25,.50,.75,.90,1.],axis=1).T
    off=sim[mask]
    graph=(sim-off.mean())/max(off.std(),1e-10)
    np.fill_diagonal(graph,0)
    def ranks(matrix):
        return rankdata(np.round(matrix,12),axis=0)/len(pages)
    return ranks(size),ranks(profile),graph


def similarity(left,right):
    return -np.abs(left[:,None,:]-right[None,:,:]).mean(axis=2)


def objective(a,b,unary,perm):
    n=len(perm)
    return float(np.sum(a*b[np.ix_(perm,perm)])/(n*(n-1))+.25*unary[np.arange(n),perm].mean())


def solve(source,target,audit):
    # This interface receives only independently ordered word-count bags. No page or line IDs.
    size,profile,a=describe(source)
    size_y,profile_y,b=describe(target)
    volume=similarity(size,size_y)
    u=.5*(volume+similarity(profile,profile_y))
    volume_perm=linear_sum_assignment(volume,maximize=True)[1]
    perm=linear_sum_assignment(u,maximize=True)[1]
    n=len(perm)
    history=[objective(a,b,u,perm)]
    swaps=[]
    for _ in range(2*n):
        aligned=b[np.ix_(perm,perm)]
        cross=a@aligned.T
        diag=np.diag(cross)
        # Change in undirected overlap excluding the i-j edge, which stays fixed.
        delta=cross+cross.T-diag[:,None]-diag[None,:]+2*a*aligned
        unary=u[:,perm]
        local=np.diag(unary)
        delta=2*delta/(n*(n-1))+.25*(unary+unary.T-local[:,None]-local[None,:])/n
        delta[np.tril_indices(n)]=-np.inf
        i,j=np.unravel_index(np.argmax(delta),delta.shape)
        if delta[i,j]<=1e-10:
            break
        perm[i],perm[j]=perm[j],perm[i]
        score=objective(a,b,u,perm)
        assert abs(score-history[-1]-delta[i,j])<1e-9
        if audit:
            value=sum(a[k,l]*b[perm[k],perm[l]] for k in range(n) for l in range(k))/(n*(n-1)/2)
            assert abs(score-(value+.25*sum(u[k,perm[k]] for k in range(n))/n))<1e-9
        history.append(score)
        swaps.append([int(i),int(j)])
    return dict(BLIND_GRAPH=perm.tolist(),VOLUME=volume_perm.tolist()),dict(objective=history,swaps=swaps)


def inventories(rows,folds,index):
    pages=defaultdict(Counter)
    for (g,p,k),words in sorted(rows.items()):
        if folds[g]!=index:
            pages[g,p].update(words)
    return pages


def fit(source,target,perm,audit):
    def recurring(pages):
        docs=Counter(w for page in pages for w in page)
        return sorted(w for w,n in docs.items() if n>=2)
    xs,ys=recurring(source),recurring(target)
    if perm is None:
        left,right=[sum(source,Counter())],[sum(target,Counter())]
    else:
        left,right=source,[target[i] for i in perm]
    anchors=bags.infer(left,right,xs,ys,audit)
    return anchors,bags.sign_code({w:Counter({y:1}) for w,y in anchors.items()},audit)


def fold(books,folds,view,index,audit):
    fg,eva=books["FG_FSG"],books[view]
    px,py=(inventories(book,folds,index) for book in (fg,eva))
    common=sorted(px.keys()&py.keys())
    assert len(common)>=4
    rosters=[]
    for side in (0,1):
        rng=np.random.default_rng(2293000+index*10+side)
        rosters.append([common[i] for i in rng.permutation(len(common))])
    xkeys,ykeys=rosters
    source=[px[k] for k in xkeys]
    target=[py[k] for k in ykeys]
    perms,trajectory=solve(source,target,audit)
    truth={k:i for i,k in enumerate(ykeys)}
    perms["TRUE_PAGE"]=[truth[k] for k in xkeys]
    n=len(common)
    shifts=sorted(range(1,n),key=lambda d:(abs(n-2*d),d))
    shift=next(d for d in shifts if all(common[i][0]!=common[(i+d)%n][0] for i in range(n)))
    wrong={k:common[(i+shift)%n] for i,k in enumerate(common)}
    perms["WRONG_PAGE"]=[truth[wrong[k]] for k in xkeys]
    lexicons,codes={},{}
    for m in MODELS:
        lexicons[m],codes[m]=fit(source,target,perms.get(m),audit)
    stocks=[{w for (g,p,k),ws in book.items() if folds[g]!=index for w in ws} for book in (fg,eva)]
    held=defaultdict(list)
    for k in sorted(fg.keys()&eva.keys()):
        if folds[k[0]]!=index or len(fg[k])!=len(eva[k]):
            continue
        for w,y in zip(fg[k],eva[k]):
            if w in stocks[0] or y in stocks[1]:
                continue
            pred=["".join(codes[m].get(c,"?") for c in w) for m in MODELS]
            held[k[0]].append([*k[1:],w,y,*pred])
    return dict(held),dict(source_order=xkeys,target_order=ykeys,assignments=perms,search=trajectory,
                           lexicons=lexicons,codes=codes,source_only_pages=len(px)-n,target_only_pages=len(py)-n)


def evaluate(held,all_evidence,seed):
    groups=sorted(held)
    if len(groups)<2:
        return dict(decision="INSUFFICIENT",groups=len(groups))
    sizes=np.array([len(held[g]) for g in groups])
    counts=np.array([[sum(r[3]==r[4+j] for r in held[g]) for j in range(len(MODELS))] for g in groups])
    rates=counts/sizes[:,None]
    variants=[rates.mean(axis=0),*((rates.sum(axis=0)-rates)/(len(groups)-1))]
    by_type=defaultdict(lambda:defaultdict(list))
    for i,g in enumerate(groups):
        for row in held[g]:
            by_type[row[2]][i].append([p==row[3] for p in row[4:]])
    for indices in by_type.values():
        z=rates.copy()
        for i,vals in indices.items():
            n=sizes[i]-len(vals)
            z[i]=(counts[i]-np.sum(vals,axis=0))/n if n else np.nan
        variants.append(np.nanmean(z,axis=0))
    variants=np.array(variants)
    draws=rates[np.random.default_rng(seed).integers(len(groups),size=(2000,len(groups)))].mean(axis=1)
    ci=np.quantile(draws,[.025,.975],axis=0)
    page_records=defaultdict(list)
    for doc in all_evidence:
        for i,k in enumerate(doc["source_order"]):
            page_records[tuple(k)].append([doc["target_order"][doc["assignments"][m][i]]==k for m in MODELS[:-1]])
    by_group=defaultdict(list)
    for (g,page),values in page_records.items():
        by_group[g].append(np.mean(values,axis=0))
    page_rates=np.array([np.mean(v,axis=0) for v in by_group.values()])
    pg=page_rates.mean(axis=0)
    pgmin=np.minimum(pg,((page_rates.sum(axis=0)-page_rates)/(len(page_rates)-1)).min(axis=0))
    sufficient=len(groups)>=8 and sizes.sum()>=80 and len(by_type)>=40
    def beats(i,j):
        return (variants[:,i]-variants[:,j]).min()>.10 and np.quantile(draws[:,i]-draws[:,j],.025)>0
    def positive(i):
        return variants[:,i].min()>.20 and ci[0,i]>.10 and beats(i,3) and beats(i,4)
    native=positive(0)
    blind=positive(1) and pgmin[1]>.20
    decision="INSUFFICIENT" if not sufficient else "BLIND_RECOVERY" if blind else "TRUE_PAGES_ONLY" if native else "UNRESOLVED"
    return dict(decision=decision,words=int(sizes.sum()),groups=len(groups),types=len(by_type),exact=rates.mean(axis=0).tolist(),
                min_omitted=variants.min(axis=0).tolist(),interval=ci.tolist(),true_pass=bool(native),
                above_volume=bool(blind and beats(1,2)),page_groups=len(by_group),pages=len(page_records),
                page_rates=pg.tolist(),min_page_omission=pgmin.tolist())
