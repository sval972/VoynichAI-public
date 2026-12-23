"""Independent E1110 cell, pair expectation and full reference replay audit."""
import gzip,hashlib,json,random,time
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import comb

ROOT=Path(__file__).resolve().parents[1]

def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def gzload(path):
    with gzip.open(ROOT/path,'rt',encoding='utf-8') as handle:
        return json.load(handle)

def main():
    start=time.monotonic();destination=ROOT/'results/E1110/v1/audit.json'
    assert not destination.exists()
    reg=load('data/metadata/E1110_preregistration.json')
    for bindings in (reg['bindings'],load('data/metadata/E1110_code_freeze.json')['bindings']):
        for path,digest in bindings.items():
            assert sha(path)==digest,path
    summary=load('results/E1110/v1/summary.json');readiness=load('results/E1110/v1/readiness.json')
    splits=load('data/metadata/folio_split.json');totaldraws=0;totalpairs=0;totalslots=0;details=[];primary=[]
    for k,original in enumerate(summary['configurations']):
        config=original['configuration']
        with gzip.open(ROOT/'results/E1109/v1'/config/'occurrences.jsonl.gz','rt',encoding='utf-8') as handle:
            ledger=[json.loads(line) for line in handle]
        assert all(splits[r['group']]['split']=='train' and r['page'] in splits[r['group']]['pages'] for r in ledger)
        cells=defaultdict(list);lines=defaultdict(list)
        for i,r in enumerate(ledger):
            cells[r['page'],tuple(r['base']),r['role'],r['y']].append(i)
            lines[r['page'],r['locus']].append(i)
        contexts=sorted(cells);cellids={context:i for i,context in enumerate(contexts)}
        slotcell=[None]*len(ledger);cellcounts={}
        movable=set()
        for context,indices in cells.items():
            n=len(indices);q=sum(ledger[i]['q'] for i in indices)
            cellcounts[context]=n,q
            if 0<q<n:
                movable.update(indices)
            for i in indices:
                slotcell[i]=context
        lineitems=[]
        for identity,indices in sorted(lines.items()):
            indices=sorted(indices,key=lambda i:ledger[i]['index'])
            assert [ledger[i]['index'] for i in indices]==list(range(1,len(indices)+1))
            assert len({ledger[i]['group'] for i in indices})==1
            lineitems.append((identity,indices,ledger[indices[0]]['group']))
        sourcebits=[int(r['q']) for r in ledger]
        plan=gzload('results/E1110/v1/'+config+'/plan.json.gz')
        assert plan['original']==sourcebits
        assert plan['slot_cells']==[cellids[c] for c in slotcell]
        assert plan['lines']==[dict(page=identity[0],locus=identity[1],group=group,slots=indices)
                               for identity,indices,group in lineitems]
        for entry,context in zip(plan['cells'],contexts):
            n,q=cellcounts[context]
            assert entry==dict(context=[context[0],list(context[1]),context[2],context[3]],slots=cells[context],n=n,k=q,variable=0<q<n)
        support=dict(slots=len(ledger),cells=len(cells),lines=len(lines),movable_slots=len(movable),
            movable_groups=len({ledger[i]['group'] for i in movable}),
            movable_lines=sum(any(i in movable for i in indices) for _,indices,_ in lineitems),
            ready=len(movable)>=50 and len({ledger[i]['group'] for i in movable})>=5 and
                sum(any(i in movable for i in indices) for _,indices,_ in lineitems)>=10,
            group_movable_slots=dict(sorted(Counter(ledger[i]['group'] for i in movable).items())))
        assert support==original['support']==plan['support']
        assert next(r for r in readiness if r['configuration']==config)==dict(configuration=config,**support)
        groups=sorted({r['group'] for r in ledger})
        def calculate(bits):
            counted={g:dict(all_pairs=0,adjacent=0) for g in groups}
            ones=Counter()
            for i,b in enumerate(bits):
                if b:
                    ones[ledger[i]['page'],ledger[i]['locus']]+=1
            for identity,indices,group in lineitems:
                q=ones[identity]
                counted[group]['all_pairs']+=comb(q,2)
                for a,b in zip(indices,indices[1:]):
                    if bits[a] and bits[b]:
                        counted[group]['adjacent']+=1
            return dict(all_pairs=sum(v['all_pairs'] for v in counted.values()),
                        adjacent=sum(v['adjacent'] for v in counted.values()),groups=counted)
        expectation={g:dict(all_pairs=F(0),adjacent=F(0)) for g in groups}
        cache={}
        def pair_probability(a,b):
            nonlocal totalpairs
            totalpairs+=1
            ca,cb=slotcell[a],slotcell[b]
            key=tuple(sorted((ca,cb)))
            if key not in cache:
                n,q=cellcounts[ca];m,p=cellcounts[cb]
                cache[key]=F(comb(q,2),comb(n,2)) if ca==cb else F(q,n)*F(p,m)
            return cache[key]
        for _,indices,group in lineitems:
            for pos,a in enumerate(indices):
                for b in indices[pos+1:]:
                    expectation[group]['all_pairs']+=pair_probability(a,b)
            for a,b in zip(indices,indices[1:]):
                expectation[group]['adjacent']+=pair_probability(a,b)
        expected={name:sum((v[name] for v in expectation.values()),F(0)) for name in ('all_pairs','adjacent')}
        receipt=load('results/E1110/v1/'+config+'/expectation.json')
        assert receipt==dict(all_pairs=str(expected['all_pairs']),adjacent=str(expected['adjacent']),
                             groups={g:{name:str(v) for name,v in data.items()} for g,data in expectation.items()})
        observed=calculate(sourcebits)
        assert observed==load('results/E1110/v1/'+config+'/observed.json')
        assert observed['groups']==original['observed_groups']
        assert receipt['groups']==original['expected_groups']
        scores={name:[] for name in ('all_pairs','adjacent')}
        with gzip.open(ROOT/'results/E1110/v1'/config/'replicates.jsonl.gz','rt',encoding='utf-8') as handle:
            for r,line in enumerate(handle):
                supplied=json.loads(line);seed=1110000+100000*k+r
                assert supplied['replicate']==r and supplied['seed']==seed
                rng=random.Random(seed);bits=sourcebits.copy()
                for context in contexts:
                    n,q=cellcounts[context]
                    if not 0<q<n:
                        continue
                    values=[0]*(n-q)+[1]*q
                    rng.shuffle(values)
                    for index,value in zip(cells[context],values):
                        bits[index]=value
                    assert sum(bits[i] for i in cells[context])==q
                assert hashlib.sha256(bytes(bits)).hexdigest()==supplied['q_sha256']
                counts=calculate(bits)
                assert all(counts[name]==supplied[name] for name in ('all_pairs','adjacent','groups'))
                for name in scores:
                    scores[name].append(counts[name])
                totaldraws+=1
                assert time.monotonic()-start<reg['phase_seconds']
        assert r+1==1999
        for name,values in scores.items():
            originalscore=original[name];mean=expected[name];obs=observed[name]
            den,num=mean.denominator,mean.numerator
            rank=F(1+sum(abs(v*den-num)>=abs(obs*den-num) for v in values),2000)
            assert originalscore['observed']==obs and F(originalscore['exact_mean'])==mean
            assert originalscore['excess']==float(obs-mean)
            assert F(originalscore['two_sided_rank'])==rank
            assert F(originalscore['upper_rank'])==F(1+sum(v>=obs for v in values),2000)
            assert F(originalscore['lower_rank'])==F(1+sum(v<=obs for v in values),2000)
            assert originalscore['reference_mean']==sum(values)/1999
            assert originalscore['minimum']==min(values) and originalscore['maximum']==max(values)
            ordered=sorted(values)
            for q in (.025,.5,.975):
                position=q*1998;i=int(position)
                value=ordered[i]+(position-i)*(ordered[min(i+1,1998)]-ordered[i])
                assert abs(value-originalscore['quantiles'][str(q)])<1e-12
            if name=='all_pairs':
                primary.append(rank)
        histogram=Counter(str(len(indices))+','+str(sum(sourcebits[i] for i in indices)) for _,indices,_ in lineitems)
        assert dict(histogram)==original['observed_line_histogram_size_qcount']
        totalslots+=len(ledger)
        details.append(dict(configuration=config,slots=len(ledger),cells=len(cells),lines=len(lines),references=1999))
    order=sorted(range(4),key=lambda i:primary[i]);adjusted=[F(0)]*4;running=F(0)
    for pos,index in enumerate(order):
        running=max(running,min(F(1),(4-pos)*primary[index]));adjusted[index]=running
    for s,p in zip(summary['configurations'],adjusted):
        assert F(s['primary_holm'])==p
    significant=all(p<=F(1,20) for p in adjusted)
    positive=all(s['all_pairs']['excess']>0 for s in summary['configurations'])
    negative=all(s['all_pairs']['excess']<0 for s in summary['configurations'])
    assert summary['outcome']==('LINE_STATE_PATTERN' if significant and positive else
        ('LINE_AVOIDANCE_PATTERN' if significant and negative else 'NO_ROBUST_DEPARTURE'))
    result=dict(passed=True,seconds=time.monotonic()-start,configurations=details,
        slots=totalslots,reference_assignments=totaldraws,exact_pair_terms=totalpairs,
        all_local_cell_margins_preserved=True,no_production_imports=True,auditor_sha256=sha('tools/audit_E1110.py'))
    destination.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
