"""One realization per line across all incident links. Exact rational sums."""
import sys,json
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import repeat_admit as a
from repeat_admit import need,OUT
MODES=('IT','ZL','IT_optional','ZL_optional','joint')
MET=('order','allocation','total')
def vary(stream,fixed,cuts):
    optional=sorted(cuts-fixed)
    for m in range(1<<len(optional)):
        pts=[0]+sorted(fixed|{t for i,t in enumerate(optional) if m>>i&1})+[len(stream)]
        yield tuple(stream[i:j] for i,j in zip(pts,pts[1:]))
def states(r,s):
    x,u,U=a.spec(r)
    y,v,V=a.spec(s)
    left=list(vary(x,u,U))
    right=list(vary(y,v,V))
    forms=list(vary(x,u&v,U|V)) if x==y else left+right
    ix={t:i for i,t in enumerate(forms)}
    need(len(ix)==len(forms) and left[-1]==tuple(r['segments']) and right[-1]==tuple(s['segments']))
    ids=[[ix[t] for t in z] for z in (left[-1:],right[-1:],left,right,forms)]
    return forms,ids
def line(words):
    hist=defaultdict(Counter)
    edges=Counter()
    actual=0
    inside=words[1:-1]
    for w in inside:hist[len(w)][w]+=1
    for i,j in zip(inside,inside[1:]):
        actual+=int(i==j)
        if len(i)==len(j):edges[len(i)]+=1
    return actual,hist,edges
def chance(c):
    n=sum(c.values())
    need(n>=2)
    return F(sum(v*(v-1) for v in c.values()),n*(n-1))
def score(x,y):
    A=x[0]+y[0]
    L=sum((n*chance(z[1][k]) for z in (x,y) for k,n in z[2].items()),F())
    P=sum((n*chance(x[1].get(k,Counter())+y[1].get(k,Counter())) for k,n in (x[2]+y[2]).items()),F())
    out=[A-L,L-P,A-P]
    need(out[0]+out[1]==out[2])
    return out+[F(A),L,P]
def best(cost,allowed,m,d):
    # multiply by d before minimization, ties use smallest full index sequence
    v={i:(F(),(i,)) for i in allowed[0]}
    for matrix,choices in zip(cost,allowed[1:],strict=True):
        v={j:min((q+d*matrix[i][j][m],path+(j,)) for i,(q,path) in v.items()) for j in choices}
    q,path=min(v.values())
    return d*q,path
def solve(lines):
    mats=[[[score(i,j) for j in y] for i in x] for x,y in zip(lines,lines[1:])]
    return mats
def segment(links):
    begin=None
    for i,ok in enumerate(links+[False]):
        if ok and begin is None:begin=i
        if not ok and begin is not None:
            yield begin,i
            begin=None
def chain(keys,records):
    words={}
    saved=[]
    parsed=[]
    for k in keys:
        forms,ix=states(*(records[w,k] for w in a.W))
        need(all(len(t)>=4 for t in forms))
        saved.append(dict(key=k,ids=ix,words=[[[len(t),words.setdefault(t,len(words))] for t in z] for z in forms]))
        parsed.append(list(map(line,forms)))
    return saved,solve(parsed)
def reduce_chain(rows,mats,keep):
    sections=[]
    for b,e in segment(keep):
        paths={}
        sums={}
        for j,mode in enumerate(MODES):
            ids=[r['ids'][j] for r in rows[b:e+1]]
            values=[]
            paths[mode]=[]
            for m in range(3):
                both=[best(mats[b:e],ids,m,d) for d in (1,-1)]
                spread=sum(len({mat[i][l][m] for i in ii for l in jj})>1
                           for mat,ii,jj in zip(mats[b:e],ids,ids[1:]))
                values.append([str(x[0]) for x in both]+[spread])
                paths[mode].append([x[1] for x in both])
            if j<2:
                raw=[mat[x[0]][y[0]][3:] for mat,x,y in zip(mats[b:e],ids,ids[1:])]
                values.append([str(sum(q)) for q in zip(*raw)])
            sums[mode]=values
        sections.append(dict(begin=b,end=e,paths=paths,sums=sums))
    return sections
def aggregate(runs,frame):
    sheets=defaultdict(list)
    for r in runs:
        for part in r[frame]:sheets[r['sheet']].append((part,r['split']))
    results={}
    for mode in MODES:
        out={}
        for m,name in enumerate(MET):
            def value(terms):
                den=sum(p['end']-p['begin'] for p in terms)
                vals=[p['sums'][mode][m] for p in terms]
                return [sum(F(v[i]) for v in vals)*100/den for i in (0,1)]+[den,sum(v[2] for v in vals)]
            by={h:value([p for p,_ in z]) for h,z in sheets.items()}
            def show(d):
                if not d:return None
                return [str(sum(t[i] for t in d.values())/len(d)) for i in (0,1)]+[
                    sum(t[2] for t in d.values()),sum(t[3] for t in d.values()),len(d),sum(t[0]!=t[1] for t in d.values())]
            total=show(by)
            splits={}
            for split in ('train','validation'):
                splits[split]=show({h:value(l) for h,z in sheets.items() if (l:=[p for p,s in z if s==split])})
            deleted={h:show({k:v for k,v in by.items() if k!=h}) for h in by}
            quire={q:show({k:v for k,v in by.items() if k.split('-')[0]!=q}) for q in {h.split('-')[0] for h in by}}
            priority=bool(total and F(total[0])>F(1,2) and all(p and F(p[0])>0 for p in [*deleted.values(),*quire.values()]))
            out[name]=dict(overall=total,splits=splits,omit_sheet=deleted,omit_quire=quire,
                        sheets={h:show({h:v}) for h,v in by.items()},priority=priority if mode=='joint' and frame=='all' else None)
        results[mode]=out
    return results
def measure(raw,roster):
    records={(r['source_id'],r['locus_id']):r for r,_,_ in raw}
    runs=[]
    for keys in roster['chains']:
        rows,mats=chain(keys,records)
        meta=[roster['rows'][k] for k in keys]
        for t,z in zip(meta,rows,strict=True):need(t['sizes']==[len(z['ids'][i]) for i in (4,2,3)])
        good=[x['same'] and y['same'] for x,y in zip(meta,meta[1:])]
        runs.append(dict(sheet=meta[0]['sheet'],split=meta[0]['label'],rows=rows,
                      all=reduce_chain(rows,mats,[True]*len(mats)),common=reduce_chain(rows,mats,good)))
    return runs
if __name__=='__main__':
    need(__debug__ and sys.argv[1:]==['once'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode)
    a.check('freeze.json')
    (OUT/'run').mkdir()
    raw=a.load()
    t=a.admit(raw)
    need(t['passed'] and a.encode(t)==(OUT/'counts.json').read_bytes())
    runs=measure(raw,t)
    a.write('run/paths.json',runs)
    a.write('run/means.json',{frame:aggregate(runs,frame) for frame in ('all','common')})
