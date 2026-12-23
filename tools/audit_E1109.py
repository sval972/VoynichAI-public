"""Independent E1109 source reconstruction and hypergeometric recurrence audit."""
import gzip,hashlib,json,time
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction as F
from math import log2
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.hypergeometric_recurrence_reference import recurrence_weights

def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def readgz(path):
    with gzip.open(ROOT/path,'rt',encoding='utf-8') as handle:
        return json.load(handle)

def independent_measure(tables):
    # Separate recurrence masses, rational convolution, and tilted-law likelihood.
    offset=0;distribution={0:F(1)};observed=0;expected=F(0);ratio=F(1)
    for counts in tables:
        a0,a1,b0,b1=counts
        n=sum(counts);y=b0+b1;k=a1+b1
        mass=recurrence_weights(n,y,k)
        observed+=b1;expected+=F(y*k,n) if n else 0
        if len(mass)==1:
            offset+=mass[0][0]
            continue
        tilted=sum((p*2**a for a,p in mass),F(0))
        ratio*=F(2**b1,1)/tilted
        shift=mass[0][0];offset+=shift
        new=defaultdict(F)
        for i,p in distribution.items():
            for a,q in mass:
                new[i+a-shift]+=p*q
        distribution=dict(new)
    distribution={offset+a:p for a,p in distribution.items()}
    assert sum(distribution.values())==1
    assert sum((a*p for a,p in distribution.items()),F(0))==expected
    return dict(observed=observed,expected=expected,excess=observed-expected,
                upper_tail=sum((p for a,p in distribution.items() if a>=observed),F(0)),
                lower_tail=sum((p for a,p in distribution.items() if a<=observed),F(0)),
                likelihood_ratio_or2=ratio,distribution=distribution,
                log2_likelihood_ratio_or2=log2(ratio.numerator)-log2(ratio.denominator))

def compare(original,oracle):
    assert original['observed']==oracle['observed']
    for field in ('expected','excess','upper_tail','lower_tail','likelihood_ratio_or2'):
        assert F(original[field]['exact'])==oracle[field],field
        assert original[field]['decimal']==float(oracle[field]),field
    d=original['distribution']
    assert {d['offset']+i:F(int(w),int(d['denominator'])) for i,w in enumerate(d['weights'])}==oracle['distribution']
    assert abs(original['log2_likelihood_ratio_or2']-oracle['log2_likelihood_ratio_or2'])<1e-12

def main():
    start=time.monotonic();output=ROOT/'results/E1109/v1/audit.json'
    assert not output.exists()
    registration=load('data/metadata/E1109_preregistration.json')
    for bindings in (registration['bindings'],load('data/metadata/E1109_code_freeze.json')['bindings']):
        for path,digest in bindings.items():
            assert sha(path)==digest,path
    split=load('data/metadata/folio_split.json')
    memberships=load('results/E030/v1/memberships.json')
    source=[]
    with gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as handle:
        for index,line in enumerate(handle):
            row=json.loads(line)
            assert row['split']==split[row['folio_group']]['split']=='train'
            assert row['page'] in split[row['folio_group']]['pages']
            if row['view'] in ('ZL|strict-v1','IT|strict-v1'):
                source.append((index,row))
    summary=load('results/E1109/v1/summary.json')
    readiness=load('results/E1109/v1/readiness.json')
    keys=('interior_r','interior_m','last_r','last_m')
    occurrence_count=0;stratum_count=0;mass_points=0
    tails=[];likelihoods=[];details=[]
    for original in summary['configurations']:
        config=original['configuration'];witness,rep=config.split('_')
        q,y=('q','y') if rep=='EVA' else ('D1','A2')
        selected=sorted([(i,r) for i,r in source if r['view']==witness+'|strict-v1'],key=lambda pair:pair[1]['locus_id'])
        assert [r['locus_id'] for _,r in selected]==sorted(memberships[witness+'|strict-v1|native'])
        expected=[];counts=defaultdict(lambda:[0,0,0,0]);groups={}
        for source_index,line in selected:
            words=line['tokens'] if rep=='EVA' else line['units']
            assert len(words)>=3 and all(words)
            for i in range(1,len(words)):
                word=words[i];prefix=word[0]==q
                base=list(word[1:]) if prefix else list(word)
                role='SECOND' if i==1 else ('LAST' if i+1==len(words) else 'INTERIOR')
                is_y=words[i-1][-1]==y
                expected.append(dict(source_index=source_index,locus=line['locus_id'],index=i,page=line['page'],
                    group=line['folio_group'],base=base,role=role,q=prefix,y=is_y,excluded=len(base)==0))
                if not base:
                    continue
                assert base[-1]==word[-1]
                # Both possible nonempty decorations preserve every previous-ending flag.
                assert ([q]+base)[-1]==base[-1]
                context=line['page'],tuple(base),role
                counts[context][2*int(is_y)+int(prefix)]+=1
                groups[context]=line['folio_group']
        with gzip.open(ROOT/'results/E1109/v1'/config/'occurrences.jsonl.gz','rt',encoding='utf-8') as handle:
            assert [json.loads(line) for line in handle]==expected
        strata=readgz('results/E1109/v1/'+config+'/strata.json.gz')
        rebuilt=[];variable_counts=Counter()
        for context,cells in sorted(counts.items()):
            n=sum(cells);ys=cells[2]+cells[3];qs=cells[1]+cells[3]
            variable=min(ys,qs)>max(0,qs-(n-ys))
            rebuilt.append(dict(context=[context[0],list(context[1]),context[2]],group=groups[context],
                counts=dict(zip(keys,cells)),n=n,variable=variable))
            if variable:
                variable_counts[groups[context]]+=n
        assert strata==rebuilt
        ready=dict(total_strata=len(strata),total_occurrences=sum(sum(c) for c in counts.values()),
            variable_strata=sum(s['variable'] for s in strata),variable_occurrences=sum(variable_counts.values()),
            variable_groups=len(variable_counts),variable_group_counts=dict(sorted(variable_counts.items())),
            ready=sum(variable_counts.values())>=50 and sum(s['variable'] for s in strata)>=10 and len(variable_counts)>=5,
            configuration=config,source_boundaries=len(expected),excluded_empty_base=sum(r['excluded'] for r in expected))
        assert ready==original['readiness']==next(r for r in readiness if r['configuration']==config)
        oracle=independent_measure(list(counts.values()))
        compare(original,oracle)
        assert original['raw_aggregate']==dict(zip(keys,[sum(c[i] for c in counts.values()) for i in range(4)]))
        for group,record in original['by_group'].items():
            subset=[c for context,c in counts.items() if groups[context]==group]
            compare(record,independent_measure(subset))
        tails.append(oracle['upper_tail']);likelihoods.append(oracle['likelihood_ratio_or2'])
        occurrence_count+=len(expected);stratum_count+=len(strata);mass_points+=len(oracle['distribution'])
        details.append(dict(configuration=config,occurrences=len(expected),strata=len(strata),
            variable_occurrences=ready['variable_occurrences'],variable_strata=ready['variable_strata']))
        assert time.monotonic()-start<registration['phase_seconds']
    order=sorted(range(4),key=lambda i:tails[i]);adj=[F(0)]*4;running=F(0)
    for position,index in enumerate(order):
        running=max(running,min(F(1),(4-position)*tails[index]));adj[index]=running
    for original,value in zip(summary['configurations'],adj):
        assert F(original['upper_tail_holm']['exact'])==value
    positive=all(lr>1 and p<=F(1,20) for lr,p in zip(likelihoods,adj))
    negative=all(lr<=1 for lr in likelihoods)
    assert summary['outcome']==('NEIGHBOR_OR2_SUPPORTED' if positive else ('OR2_NOT_SUPPORTED' if negative else 'INCONCLUSIVE'))
    result=dict(passed=True,seconds=time.monotonic()-start,configurations=details,
        occurrence_identities=occurrence_count,strata=stratum_count,full_distribution_mass_points=mass_points,
        independent_recurrence=True,no_production_imports=True,
        reused_reference_sha256=sha('src/statistics/hypergeometric_recurrence_reference.py'),auditor_sha256=sha('tools/audit_E1109.py'))
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
