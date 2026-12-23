"""Higher word-flag memory at exact pair counts; no manuscript source retrieval."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import permutations,product
from math import fsum,log2,prod
import json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1504 as old
from tools import E1399 as prior
from tools import E1511 as compare
paths=prior.previous.paths;base,archive,encode=old.base,old.archive,old.encode
OUT='results/E1518';REG='data/metadata/E1518_registration.json';PROTOCOL='experiments/E1518_FLAG_MARKOV_TYPE_PROTOCOL.md'
SOURCES={'producer':'a53e78e0ac2555ac21fd8c67f484cafe2f6b63617d7c756acfc2976e6a7d0de4','auditor':'35669f09db17fb6e8ba3af6de14d651e60c826009bd94c71920c08741942a53e'}
CONTRASTS=('trigram_uniform','position_uniform','trigram_position')


def digest(x):return sha256(encode(x)).hexdigest()


def inventory(seq,lengths):return Counter(zip(lengths[1:-1],seq[1:-1]))


def compatible(seq,lengths,audit):
    bounds,variants=paths.spellings(paths.signature(seq),audit);bag=inventory(seq,lengths)
    keep=[s for s in variants if inventory(s,lengths)==bag]
    assert seq in keep if variants else max(bounds)>4096
    return bounds,keep


def events(seq):return ((a,b,c,int(i>=len(seq)//2)) for i,(a,b,c) in enumerate(zip(seq,seq[1:],seq[2:]),2))


def tables(training,audit):
    if audit:
        held={f:Counter(e for fold,seq in training if fold==f for e in events(seq)) for f in range(5)};total=sum(held.values(),Counter());return {f:total-held[f] for f in range(5)}
    return {f:Counter(e for fold,seq in training if fold!=f for e in events(seq)) for f in range(5)}


def law(counts):
    B,T,P=(defaultdict(Counter) for _ in range(3))
    for (a,b,c,h),n in counts.items():B[b][c]+=n;T[a,b][c]+=n;P[b,h][c]+=n
    @lru_cache(maxsize=256)
    def ratio(model,a,b,c,h):
        baseline=F(2*B[b][c]+1,2*B[b].total()+4);context=T[a,b] if model=='trigram' else P[b,h]
        return (context[c]+20*baseline)/((context.total()+20)*baseline)
    return ratio,B,T,P


def normalized(seq,variants,ratio,model,audit):
    observed=variants.index(seq)
    if audit:
        weights=[prod((ratio(model,*e) for e in events(s)),start=F(1)) for s in variants];Z=sum(weights,F());q=weights[observed]/Z;assert Z>0 and 0<q<=1
        return log2(q.numerator)-log2(q.denominator)
    logs=[fsum(log2(float(ratio(model,*e))) for e in events(s)) for s in variants];top=max(logs);Z=fsum(2**(x-top) for x in logs);assert 1<=Z<=len(variants)
    return logs[observed]-top-log2(Z)


def prepare(view,split,folds,audit,budget,checkpoint):
    features=view['features'];flags=[f['flags'] for f in features];assert all(type(f['flags']) is int and 0<=f['flags']<4 and type(f['length']) is int and f['length']>0 and len(f['word_digest'])==64 for f in features)
    records=[];queries=[];training=[];seen=set();loci=set()
    for row in view['rows']:
        budget();assert row['source_index'] not in seen and row['locus'] not in loci;seen.add(row['source_index']);loci.add(row['locus']);assert split[row['group']]['split']=='train' and row['page'] in split[row['group']]['pages'] and row['fold']==folds[row['group']]
        ws=row['states'];L=row['lengths'];assert 2<=len(ws)<=63 and all(type(w) is int and 0<=w<len(features) for w in ws) and L==[features[w]['length'] for w in ws];seq=tuple(flags[w] for w in ws)
        r={k:row[k] for k in ('source_index','locus','page','group','fold','tail_digest')};r.update(states=list(seq),lengths=L,tail_words=len(seq));records.append(r)
        if len(seq)<3:r['status']='SHORT'
        else:
            training.append((row['fold'],seq));bounds,variants=compatible(seq,L,audit);r.update(bounds=bounds,variants=len(variants),variant_sha256=digest(variants),status='MUTABLE' if len(variants)>1 else 'SINGLETON' if variants else 'OVER_CAP')
            if len(variants)>1:queries.append((r,seq,variants))
        checkpoint(dict(stage='CLASS',locus=row['locus'],status=r['status'],variants=r.get('variants')))
    groups=sorted({r['group'] for r,_,_ in queries});fs=sorted({r['fold'] for r,_,_ in queries});support=dict(lines=len(records),tail_words=sum(r['tail_words'] for r in records),all_groups=len({r['group'] for r in records}),mutable_lines=len(queries),mutable_groups=groups,mutable_folds=fs,status_counts=dict(sorted(Counter(r['status'] for r in records).items())),passes=len(queries)>=30 and len(groups)>=10 and fs==list(range(5)))
    return dict(records=records,support=support),queries,training


def score(prepared,audit,seed,budget,checkpoint):
    record,queries,training=prepared;ts=tables(training,audit);laws={f:law(c)[0] for f,c in ts.items()};groups=defaultdict(list)
    for r,seq,variants in queries:
        budget();a,b=[normalized(seq,variants,laws[r['fold']],m,audit) for m in ('trigram','position')];zero=-log2(len(variants));gains=[prior.tied(a-zero),prior.tied(b-zero),prior.tied(a-b)];assert abs(gains[0]-gains[1]-gains[2])<=3e-10
        r.update(log_probabilities=[a,b,zero],gains=gains);groups[r['group']].append(gains);checkpoint(dict(stage='SCORED',locus=r['locus'],log_probabilities=r['log_probabilities']))
    sampler=base.reference_bootstrap if audit else base.bootstrap;boot={k:sampler([dict(group=g,glyphs=len(rs),gain_bits=prior.tied(fsum(v[j] for v in rs))) for g,rs in sorted(groups.items())],seed) for j,k in enumerate(CONTRASTS)}
    return record|dict(summaries={k:b['summary'] for k,b in boot.items()},bootstrap=boot,group_gains={g:dict(lines=len(rs),contrasts=[prior.tied(fsum(v[j] for v in rs)) for j in range(3)]) for g,rs in sorted(groups.items())},fitting_events={str(f):c.total() for f,c in ts.items()},fitting_counts_sha256={str(f):digest(sorted(c.items())) for f,c in ts.items()})


def evaluate(saved,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];prepared={v:prepare(saved['views'][v],split,folds,audit,budget,lambda x:checkpoint(x|dict(view=v))) for v in base.VIEWS}
    assert [(d[0]['support']['lines'],d[0]['support']['tail_words'],d[0]['support']['all_groups']) for d in prepared.values()]==[(682,5000,43),(1575,12676,45)]
    if not all(d[0]['support']['passes'] for d in prepared.values()):return dict(outcome='UNASSESSABLE_FLAG_CLASS_SUPPORT',views={v:d[0] for v,d in prepared.items()})
    views={v:score(d,audit,1518000+i,budget,lambda x:checkpoint(x|dict(view=v))) for i,(v,d) in enumerate(prepared.items())};outcome=prior.decision([d['summaries'] for d in views.values()]);return dict(outcome=outcome,views=views)


def selfcheck():
    cases=[((0,1,0,2,0,1,0),[2]*7),((0,1,2,0,1,0),[2,3,2,3,2,2]),((0,0,0),[1,2,1])];checked=0
    for seq,L in cases:
        a,vs=compatible(seq,L,False);b,ws=compatible(seq,L,True);brute=sorted({p for p in permutations(seq) if paths.signature(p)==paths.signature(seq) and inventory(p,L)==inventory(seq,L)})
        assert a==b and vs==ws==brute
        T=[[F(1+a+2*b,10+4*a+12) for b in range(4)] for a in range(4)]
        # Any positive row weights cancel at fixed transitions, even unnormalized.
        masses=[prod((T[a][b] for a,b in zip(s,s[1:])),start=F(1)) for s in vs];assert len(set(masses))==1;checked+=len(vs)
    seq,L=cases[0];_,vs=compatible(seq,L,False);assert len(vs)>1
    train=[(f,tuple((a+f)%4 for a in seq)) for f in range(5)]
    assert tables(train,False)==tables(train,True)
    ratio,B,T,P=law(tables(train,False)[4])
    for model in ('trigram','position'):
        qs=[];raw=[];full=[]
        for s in vs:
            p=prod((ratio(model,*e) for e in events(s)),start=F(1));raw.append(p)
            first=F(2*B[s[0]][s[1]]+1,2*B[s[0]].total()+4)
            full.append(first*prod((ratio(model,a,b,c,h)*F(2*B[b][c]+1,2*B[b].total()+4) for a,b,c,h in events(s)),start=F(1)))
            x=normalized(s,vs,ratio,model,False);y=normalized(s,vs,ratio,model,True);assert abs(x-y)<1e-10;qs.append(2**x)
        assert abs(fsum(qs)-1)<1e-12 and [p/sum(raw) for p in raw]==[p/sum(full) for p in full]
        assert fsum(float(p/sum(raw))*log2(float(p/sum(raw))*len(vs)) for p in raw)>1e-8
    empty=law(Counter())[0];assert all(empty('trigram',a,b,c,h)==empty('position',a,b,c,h)==1 for a,b,c,h in product(range(4),range(4),range(4),range(2)))
    capped=(0,)+tuple(x for a in range(1,11) for x in (a,0));assert paths.spellings(paths.signature(capped),False)[1]==[]
    # Whole-word multiplicity really is constant across projected flag paths.
    words=(0,1,2,3,4);fl=[0,1,0,1,0];ls=[2]*5;actual=Counter(tuple(fl[w] for w in (0,*p,4)) for p in permutations(words[1:-1]));assert len(set(actual.values()))==1
    repeated=Counter(tuple(fl[w] for w in (0,*p,4)) for p in set(permutations((1,1,2,3))));assert len(set(repeated.values()))==1
    changed=train[:4]+[(4,(3,3,3,3))];assert tables(train,False)[4]==tables(changed,True)[4]
    features=[dict(flags=0,length=1,word_digest='0'*64)];row=dict(group='owned',page='owned',fold=0,source_index=0,locus='owned.1',tail_digest='0'*64,states=[0,0,0],lengths=[1,1,1]);view=dict(rows=[row],features=features)
    a=prepare(view,{'owned':dict(split='train',pages=['owned'])},{'owned':0},False,lambda:None,lambda x:None);assert a[0]['support']['status_counts']=={'SINGLETON':1}
    try:prepare(view,{'owned':dict(split='validation',pages=['owned'])},{'owned':0},False,lambda:None,lambda x:None)
    except AssertionError:pass
    else:raise AssertionError('protected role accepted')
    ff=[dict(flags=f,length=2,word_digest=sha256(str(f).encode()).hexdigest()) for f in range(4)]
    rr=[dict(group=str(i//3),page=str(i//3),fold=(i//3)%5,source_index=i,locus=f'owned.{i}',tail_digest='0'*64,states=list(seq),lengths=L) for i in range(30)]
    ss={str(g):dict(split='train',pages=[str(g)]) for g in range(10)};fold={str(g):g%5 for g in range(10)}
    prepared=[prepare(dict(rows=rr,features=ff),ss,fold,audit,lambda:None,lambda x:None) for audit in (False,True)];assert all(d[0]['support']['passes'] for d in prepared)
    aa=score(prepared[0],False,1518000,lambda:None,lambda x:None);bb=score(prepared[1],True,1518000,lambda:None,lambda x:None);assert compare.compare(aa,bb)[0]<1e-8
    return dict(exhaustive_paths_checked=checked,independent_queue_enumeration=True,fixed_pairs_L_inventory=True,firstorder_constant_density=True,wholeword_projection_multiplicity=True,direct_ratio_normalizers=True,exact_fraction_log_agreement=True,positive_KL_controls=True,emptycontext_uniform=True,offfold_subtraction_equal=True,queuecap_refusal=True,protected_role_refused=True,owned_pipeline_accounting=True,owned_full_score_bootstrap_replay=True,repeated_word_projection=True,queryfold_leakage_refused=True)


def main(audit,preflight):
    checks=selfcheck()
    if preflight:print(json.dumps(checks,sort_keys=True));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);path=f'results/E1504/{ph}.json.gz';assert reg['sources'][ph]=={path:SOURCES[ph]} and checks==reg['scientific_checks'] and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1518.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,source=path,sha256=SOURCES[ph]));start=time.monotonic()
    def budget():assert time.monotonic()-start<240,'TIME_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            journal.write(json.dumps(dict(path=path,sha256=SOURCES[ph]))+'\n');journal.flush();saved=json.loads(archive.read_once(path,SOURCES[ph],cap=8*1024**2))
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(saved,audit,budget,checkpoint)
        budget();maximum=None
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')};maximum=compare.compare(result,base.readgz(OUT+'/producer.json.gz'));assert maximum[0]<=1e-8
        assert len(encode(result))<64*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,outputs={output:base.sha(output)},seconds=time.monotonic()-start,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
