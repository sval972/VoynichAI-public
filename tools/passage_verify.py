"""Independent checks, using only frozen local input, completed receipts and metadata."""
import sys,json,gzip,time,csv,statistics,math
from pathlib import Path
from collections import defaultdict,Counter
from hashlib import sha256
from fractions import Fraction as F
from itertools import accumulate,combinations
P=Path(__file__).resolve().parents[1]/'reports/passage'
R=P/'run'
V=R/'private'
def read(name):return json.loads(gzip.decompress((V/name).read_bytes()))
def position_index(lines):
    d=defaultdict(list)
    for i,s in enumerate(lines):
        back=s[::-1]
        for j in range(15,len(s)+1):d[back[j-15:j]].append((i,len(s)-j))
    return d
def lookup(lines,qs,ref):
    bit=[]
    for q,t in zip(qs,lines,strict=True):
        v=0
        b=t[::-1]
        for j in range(15,len(t)+1):v|=ref.get(b[j-15:j],0)
        bit.append(v-(v&(1<<q)))
    return bit
def recompute(masks,qs,n):
    # Remove each gathering from every individual query's possible donors.
    nums=[[0]*n for _ in range(n+1)]
    for i,mask in enumerate(masks):
        if mask:
            q=qs[i]
            nums[0][q]+=1
            for j in range(n):
                if q!=j and mask&~(1<<j):nums[j+1][q]+=1
    freq=Counter(qs)
    return [sum(F(count,freq[k]) for k,count in enumerate(v) if k!=j-1)/(n-int(j>0)) for j,v in enumerate(nums)]
def preserved(original,bank,pages,sample,kind):
    balance=Counter()
    change=0
    for old,row,p,new in zip(original,bank,pages,sample,strict=True):
        assert len(old)==len(new)
        if old==new:continue
        change+=1
        if kind=='tri':
            assert old[:2]==new[:2] and old[-2:]==new[-2:]
            assert sorted(old[i:i+3] for i in range(len(old)-2))==sorted(new[i:i+3] for i in range(len(new)-2))
        else:
            i=0
            for j,x in enumerate(row):
                y=new[i:i+len(x)]
                i+=len(x)
                if x==y:continue
                assert 0<j<len(row)-1 and (x[0],x[-1])==(y[0],y[-1])
                balance[p,x]+=1
                balance[p,y]-=1
    assert all(v==0 for v in balance.values())
    return change
def matching(edges):
    used=set()
    for x,y in sorted(edges):
        if x not in used and y not in used:used.update((x,y))
    nodes={i for e in edges for i in e}
    return [len(used)//2,min(len(used),len(nodes)//2,len(edges))]
def detail(pos,qs,lines,keys,bank,cuts):
    pairs=defaultdict(set)
    starts=defaultdict(set)
    labels=set()
    qs_pairs=set()
    supporting=set()
    for sub,occ in pos.items():
        for (i,s),(j,t) in combinations(occ,2):
            if qs[i]==qs[j]:continue
            assert i<j
            labels.add(sub)
            pairs[keys[i],keys[j]].add(sub)
            starts[i,j,t-s].add(s)
            qs_pairs.add(tuple(sorted((qs[i],qs[j]))))
            supporting.update([i,j])
    def describe(i,start,end):
        offsets=[0,*accumulate(map(len,bank[i]))]
        b=dict(zip(offsets,['edge',*cuts[i],'edge'],strict=True))
        token=next((x for x,l,h in zip(bank[i],offsets,offsets[1:]) if l<=start and end<=h),None)
        return [keys[i],start,end,len(lines[i]),b.get(start,'inside'),b.get(end,'inside')],token
    runs=[]
    templates=Counter()
    for (i,j,delta),ss in sorted(starts.items()):
        for s in sorted(ss):
            if s-1 in ss:continue
            hi=s
            while hi+1 in ss:hi+=1
            end=hi+15
            x=lines[i][s:end]
            assert x==lines[j][s+delta:end+delta]
            l,a=describe(i,s,end)
            r,b=describe(j,s+delta,end+delta)
            templates[x]+=1
            runs.append([l,r,a is not None and a==b])
    return dict(distinct15=len(labels),line_pairs=len(pairs),gathering_pairs=len(qs_pairs),lines=len(supporting),
        disjoint_lines=matching(pairs),disjoint_gatherings=matching(qs_pairs),paired_starts=sum(map(len,starts.values())),
        lengths=Counter(x[2]-x[1] for x,y,c in runs),runs=len(runs),same_word=sum(c for x,y,c in runs),
        distinct_maximal=len(templates),max_reuse=max(templates.values(),default=0),
        multiplicities=Counter(templates.values()),boundaries=Counter(t[4]+'/'+t[5] for x,y,c in runs for t in (x,y))),pairs,runs
def screen(base,ctrl):
    avg=[sum(c)/len(c) for c in zip(*ctrl)]
    diff=[x-y for x,y in zip(base,avg,strict=True)]
    above=sum(c[0]>=base[0] for c in ctrl)
    varying=len({x[0] for x in ctrl})>1
    return dict(base=float(base[0]),mean=float(avg[0]),sd=statistics.stdev(float(x[0]) for x in ctrl),
        at_least=above,variation=varying,excess=[float(x*1000) for x in diff],
        omission_means=list(map(float,avg[1:])),passed=diff[0]>=F(5,1000) and above<=9 and min(diff[1:])>0 and varying)
def main():
    t=time.monotonic()
    for path,sha in json.loads((P/'freeze.json').read_bytes()).items():
        assert sha256(Path(path).read_bytes()).hexdigest()==sha
    receipts=json.loads((R/'hashes.json').read_bytes())
    assert len(receipts)==799 and receipts['input.gz']==json.loads((R/'input.json').read_bytes())['sha']
    for k,h in receipts.items():assert sha256((V/k).read_bytes()).hexdigest()==h
    meta=json.loads((P/'support.json').read_bytes())
    out={}
    evidence={}
    common={}
    seeds=set()
    for w,(keys,bank,pages,qs,gs) in read('input.gz').items():
        rows=meta[w]['rows']
        assert keys==sorted(k for k,v in rows.items() if v['status'] in ('strict','spacing'))
        for k,v,p,q in zip(keys,bank,pages,qs,strict=True):
            a=rows[k]
            assert p==a['page'] and gs[q]==a['q'] and list(map(len,v))==a['slot_sizes']
        lines=list(map(''.join,bank))
        pos=position_index(lines)
        ref={s:sum(1<<x for x in {qs[i] for i,_ in pp}) for s,pp in pos.items()}
        n=len(gs)
        summary,pairs,runs=detail(pos,qs,lines,keys,bank,[rows[k]['cuts'] for k in keys])
        common[w]=pairs
        evidence[w]=runs
        base=read(w+'.original.gz')
        masks=lookup(lines,qs,ref)
        true=recompute(masks,qs,n)
        assert masks==base['masks'] and true==[F(*f) for f in base['rates']]
        assert summary['lines']==sum(bool(m) for m in masks)
        info=defaultdict(Counter)
        for i,k in enumerate(keys):
            for g in [rows[k]['split'],gs[qs[i]]]:
                info[g].update(lines=1,hits=int(bool(masks[i])))
        panel=dict(summary=summary,by_group=info,order=gs,observed=list(map(float,true)))
        out[w]=panel
        for arm in ['tri','word']:
            changes=[]
            ctrl=[]
            raw=[]
            splits=defaultdict(list)
            for j in range(199):
                receipt=read(f'{w}.{arm}.{j}.gz')
                sd=int(sha256(('passage15-%s-%s-%d'%(w,arm,j)).encode()).hexdigest(),16)
                assert sd==receipt['seed'] and sd not in seeds
                seeds.add(sd)
                sample=receipt['lines']
                delta=preserved(lines,bank,pages,sample,arm)
                assert delta==receipt['changed']
                changes.append(delta)
                m=lookup(sample,qs,ref)
                assert m==receipt['masks']
                raw.append(sum(bool(v) for v in m))
                for label in ('train','validation'):
                    splits[label].append(sum(bool(m[i]) for i,k in enumerate(keys) if rows[k]['split']==label))
                score=recompute(m,qs,n)
                assert score==[F(*f) for f in receipt['rates']]
                ctrl.append(score)
                if j in (99,198):print(w,arm,j+1,round(time.monotonic()-t),flush=True)
            decision=screen(true,ctrl)
            # Compare to producer arithmetic via integer numerators over common denominators.
            z=[read(f'{w}.{arm}.{j}.gz')['rates'] for j in range(199)]
            sums=[sum(a for a,b in v) for v in zip(*z)]
            for v in z:assert [b for a,b in v]==[b for a,b in base['rates']]
            x=base['rates'][0][0]
            values=[v[0][0] for v in z]
            assert decision['passed']==((x*199-sums[0])*200>=199*base['rates'][0][1] and
                sum(v>=x for v in values)<10 and max(values)!=min(values) and
                all(199*a>b for (a,_),b in zip(base['rates'][1:],sums[1:])))
            panel[arm]=dict(**decision,changed=changes,raw=raw,split_hits=splits,values=[float(v[0]) for v in ctrl])
    assert len(seeds)==796
    both=common['IT'].keys()&common['ZL'].keys()
    same=[p for p in sorted(both) if common['IT'][p]&common['ZL'][p]]
    evidence.update(shared=sorted(both),identical=same)
    out['paired']=dict(shared=len(both),literal=len(same))
    out['pass']=all(out[w][arm]['passed'] for w in ('IT','ZL') for arm in ('tri','word'))
    for file,d in [('locations.json',evidence),('verified.json',out)]:
        path=R/file
        b=(json.dumps(d,sort_keys=True,indent=1)+'\n').encode()
        if path.exists():assert path.read_bytes()==b
        else:
            with path.open('xb') as f:f.write(b)
    print('Verified 796 seeds. Joint:',out['pass'])
if __name__=='__main__':
    if not __debug__ or sys.argv[1:]!=['audit']:raise SystemExit(2)
    main()
