"""Boundary-only capacity: fixed held-out word laws, no table or strength fit."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import comb,inf,isfinite,nextafter
from pathlib import Path
import copy,json,subprocess,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1480 as old,E1539_interval as I
from tools.E1520 import base,archive,encode
from tools.E1519_cost import working_set
OUT='results/E1539';REG='data/metadata/E1539_registration.json';PROTOCOL='experiments/E1539_BOUNDARY_CAPACITY_PROTOCOL.md'
FRAMES={'results/E1165/v1/ZL_EVA/frame.json.gz':'5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c','results/E1165/v1/IT_EVA/frame.json.gz':'420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b'}
SOURCES={ph:FRAMES|{f'results/E1533/{ph}.json.gz':h} for ph,h in [('producer','f4838aebabd043cf5d78c6cb1a416a0ec4fd92ffc0ffb55204e2b96e00a527dd'),('auditor','be40453f921a91e0b88b296a877140d9694106b23d662913f98a365cd35cd815')]}

def float_lower(x):
    v=float(x);return nextafter(v,-inf) if F.from_float(v)>x else v

def exact_bootstrap(groups,seed,audit):
    names=sorted(groups);vs=[float(groups[g]['gap_lower']) for g in names];assert all(isfinite(x) for x in vs);rat=[F.from_float(v) for v in vs];D=max(x.denominator for x in rat);units=[int(x*D) for x in rat];n=len(names);rng=np.random.Generator(np.random.PCG64(seed))
    ix=[rng.integers(0,n,size=n).tolist() for _ in range(2000)] if audit else rng.integers(0,n,size=(2000,n)).tolist()
    draws=[sum(units[i]*k for i,k in Counter(row).items()) if audit else sum(units[i] for i in row) for row in ix];ordered=sorted(draws)
    def quantile(q):
        k=q*(len(ordered)-1);a=k.numerator//k.denominator;b=min(a+1,len(ordered)-1);return (F(ordered[a])+(k-a)*(ordered[b]-ordered[a]))/(D*n)
    mean=F(sum(units),D*n);lo=quantile(F(1,40));hi=quantile(F(39,40));return dict(indices=ix,integer_draw_sums=[str(x) for x in draws],integer_unit_denominator=str(D),groups=names,summary=dict(mean=float(mean),low=float(lo),high=float(hi),mean_bound_fraction=str(mean),low_bound_fraction=str(lo),high_bound_fraction=str(hi),negative_groups=sum(x<0 for x in units)))

def compare(a,b,path='root'):
    if isinstance(a,dict) and 'integer_draw_sums' in a:
        assert a.keys()==b.keys() and a['groups']==b['groups'] and a['indices']==b['indices'];n=len(a['groups']);da=int(a['integer_unit_denominator'])*n;db=int(b['integer_unit_denominator'])*n;assert da>0 and db>0 and len(a['integer_draw_sums'])==len(b['integer_draw_sums'])==len(a['indices'])==2000
        delta=max((abs(float(F(int(x),da)-F(int(y),db))),path+'.normalized_exact_draw') for x,y in zip(a['integer_draw_sums'],b['integer_draw_sums'],strict=True));assert delta[0]<=1e-8,delta
        return max(delta,*(compare(a[k],b[k],path+'.'+k) for k in a if k not in ('integer_draw_sums','integer_unit_denominator')))
    if path.endswith('_bound_fraction'):
        d=abs(float(F(a)-F(b)));assert d<=1e-8,(path,a,b);return d,path
    if isinstance(a,float) or isinstance(b,float):d=abs(a-b);assert d<=1e-8,(path,a,b);return d,path
    if isinstance(a,dict):assert a.keys()==b.keys(),path;return max((compare(a[k],b[k],path+'.'+str(k)) for k in a),default=(0.,path))
    if isinstance(a,list):assert len(a)==len(b),path;return max((compare(x,y,path+'.'+str(i)) for i,(x,y) in enumerate(zip(a,b,strict=True))),default=(0.,path))
    assert a==b,(path,a,b);return 0.,path

def prepare(frame,fits,split,folds,audit):
    base.validate_frame(frame,split,folds,base.ALPHABET);assert len({r['source_index'] for r in frame})==len(frame) and len({r['locus'] for r in frame})==len(frame) and all(r.get('analysis_role','train')=='train' for r in frame);assert set(fits)==set(map(str,range(5)))
    rows=[];groupcounts=defaultdict(Counter)
    for r in frame:
        words=r['line'].split(' ')[1:];assert 2<=len(words)<=63;counts=Counter(words);groupcounts[r['group']].update(words);repeat=sum(comb(n,2) for n in counts.values()) if not audit else sum(words[i]==words[j] for i in range(len(words)) for j in range(i+1,len(words)));identity={k:r[k] for k in ('source_index','locus','page','group','fold')};rows.append(identity|dict(words=len(words),pairs=comb(len(words),2),observed_repeats=repeat,tail_digest=sha256(encode(words)).hexdigest()))
    allcounts=Counter(w for r in frame for w in r['line'].split(' ')[1:]);prepared={}
    for f in range(5):
        fit=fits[str(f)];membership=fit['fitting_groups'];assert set(membership)=={'A','B'} and not(set(membership['A'])&set(membership['B']));assert all(len(gs)==len(set(gs)) and all(g in groupcounts and split[g]['split']=='train' and folds[g]!=f for g in gs) for gs in membership.values())
        counts=allcounts-Counter(w for r in frame if r['fold']==f for w in r['line'].split(' ')[1:]) if audit else Counter(w for r in frame if r['fold']!=f for w in r['line'].split(' ')[1:]);classes={}
        for z,gs in membership.items():
            c=Counter()
            if audit:
                for g in reversed(gs):c.update(groupcounts[g])
            else:c=Counter(w for r in frame if r['group'] in gs for w in r['line'].split(' ')[1:])
            assert len(gs)>=5 and len({folds[g] for g in gs})>=3 and c.total()>=100;classes[z]=c
        assert sha256(encode(counts)).hexdigest()==fit['count_digest'] and {z:sha256(encode(c)).hexdigest() for z,c in classes.items()}==fit['class_digests'];p=F(len(membership['A'])+1,sum(len(gs) for gs in membership.values())+2);assert str(p)==fit['prior_exact'];prepared[f]=dict(counts=counts,classes=classes,prior=p,fit=fit)
    return rows,prepared

def kernel(b):
    letters=b.alphabet;initial=[b.initial[c] for c in letters];first=[[b.row((old.prior.START,c))[v] for v in (*letters,old.prior.EOS)] for c in letters];body=[[[b.row((a,c))[v] for v in (*letters,old.prior.EOS)] for c in letters] for a in letters];assert all(isinstance(x,F) for x in initial) and all(isinstance(x,F) for rs in body for r in rs for x in r);return initial,first,body,letters

def view(frame,fits,split,folds,audit,seed,budget,checkpoint):
    rows,prepared=prepare(frame,fits,split,folds,audit);kernels={}
    for f,data in prepared.items():
        kernels[str(f)]={}
        for z in ('A','B'):
            budget();b=old.ProfileLaw(data['counts'],data['classes'][z],sorted(base.ALPHABET),True);ini,first,body,letters=kernel(b);one=I.absorption(ini,first,body,letters,1,audit,budget);two=I.absorption(ini,first,body,letters,2,audit,budget);coeff=I.coefficients(one,two,ini,letters,audit);caps={str(N):I.repeat_upper(N,coeff) for N in range(2,64)};record=dict(prior_exact=str(data['prior']),fit=data['fit'],ordinary_mass=one,collision_mass=two,coefficients=coeff,repeat_probability_upper=caps);kernels[str(f)][z]=record;checkpoint(dict(stage='CLASS_BOUND_COMPLETE',fold=f,label=z,record=record))
    groups={};output=[]
    for r in rows:
        budget();f=r['fold'];N=r['words'];p=prepared[f]['prior'];terms=[]
        for prior,z in ((p,'A'),(1-p,'B')):terms.append(I.positive_mul(I.exact(prior),I.point(kernels[str(f)][z]['repeat_probability_upper'][str(N)])))
        upper=float(I.positive_mul(I.point(r['pairs']),I.positive_add(*terms))[1]);assert isfinite(upper) and upper>=0;g=groups.setdefault(r['group'],dict(pairs=0,observed_repeats=0,upper_expected_repeats=0.,lines=0));g['pairs']+=r['pairs'];g['observed_repeats']+=r['observed_repeats'];g['upper_expected_repeats']=nextafter(g['upper_expected_repeats']+upper,inf);g['lines']+=1;output.append(r|dict(upper_expected_repeats=upper))
    for g in groups.values():
        exactgap=1000*(F(g['observed_repeats'])-F.from_float(g['upper_expected_repeats']))/g['pairs'];g['gap_lower']=float_lower(exactgap);g['gap_bound_fraction']=str(exactgap);g['observed_rate']=float(F(1000*g['observed_repeats'],g['pairs']));g['upper_expected_rate']=float(I.divide(I.positive_mul(I.point(1000),I.point(g['upper_expected_repeats'])),I.point(g['pairs']))[1])
    boot=exact_bootstrap(groups,seed,audit);return dict(rows=output,groups=groups,kernels=kernels,bootstrap=boot,support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),groups=len(groups),pairs=sum(r['pairs'] for r in rows)),claim='Fixed marginal coherent-positive boundary family, initialB/homogeneouswithin-line/Ngiven; no lambda/table selection')

def decision(views):
    if all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in views.values()):
        robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in views.values());return 'GROUP_SENSITIVITY_ROBUST_OBSTRUCTION' if robust else 'COHORT_ONLY_OBSTRUCTION'
    return 'BOUND_UNRESOLVED'

def evaluate(frames,fitcontainers,split,folds,audit,budget,checkpoint,owned_expected=None):
    views={v:view(frames[v],fitcontainers['views'][v]['fits'],split,folds,audit,1539000+10000*i,budget,lambda r:checkpoint(r|dict(view=v))) for i,v in enumerate(base.VIEWS)};assert [(d['support']['lines'],d['support']['tailwords'],d['support']['groups']) for d in views.values()]==(owned_expected if owned_expected is not None else [(682,5000,43),(1575,12676,45)]);return dict(outcome=decision(views),views=views,no_coupling_fit_grid_or_generation=True)

def fixture():
    alphabet=sorted(base.ALPHABET);frames={};fitcontainers=dict(views={});split={};folds={}
    for vi,(v,lines,ngroups) in enumerate((('ZL_EVA',682,43),('IT_EVA',1575,45))):
        gs=[f'owned{vi}g{j}' for j in range(ngroups)];roles={g:('A' if j%2==0 else 'B') if j<ngroups-1 else '?' for j,g in enumerate(gs)}
        for j,g in enumerate(gs):split[g]=dict(split='train',pages=[g+'r']);folds[g]=j%5
        rows=[]
        for i in range(lines):
            g=gs[i%ngroups];N=2+i%62;bank=['daiin','qokeedy','chedy','ol','qotedy',alphabet[i%len(alphabet)]];ws=[bank[(i+j)%len(bank)] for j in range(N)];line='o '+' '.join(ws);rows.append(dict(source_index=i,locus=g+'r.'+str(i),page=g+'r',group=g,fold=folds[g],line=line,K=N+1,glyphs=sum(map(len,['o',*ws]))))
        fits={}
        for f in range(5):
            counts=Counter(w for r in rows if r['fold']!=f for w in r['line'].split(' ')[1:]);members={z:sorted(g for g in gs if folds[g]!=f and roles[g]==z) for z in ('A','B')};classes={z:Counter(w for r in rows if r['group'] in members[z] for w in r['line'].split(' ')[1:]) for z in members};fits[str(f)]=dict(prior_exact=str(F(len(members['A'])+1,sum(len(x) for x in members.values())+2)),fitting_groups=members,count_digest=sha256(encode(counts)).hexdigest(),class_digests={z:sha256(encode(c)).hexdigest() for z,c in classes.items()})
        frames[v]=rows;fitcontainers['views'][v]=dict(fits=fits)
    return frames,fitcontainers,split,folds

def selfcheck():
    frames,fits,split,folds=fixture();prepared=[prepare(frames['ZL_EVA'],fits['views']['ZL_EVA']['fits'],split,folds,a) for a in (False,True)];assert prepared[0]==prepared[1];groups={'a':dict(gap_lower=1/3),'b':dict(gap_lower=2.),'c':dict(gap_lower=-1.25)};a,b=[exact_bootstrap(groups,1539000,q) for q in (False,True)];assert a==b;compare(a,json.loads(encode(a)))
    for kind in ('role','fold','membership','digest'):
        ff=copy.deepcopy(frames['ZL_EVA']);fit=copy.deepcopy(fits['views']['ZL_EVA']['fits']);fs=dict(folds)
        if kind=='role':ff[0]['analysis_role']='validation'
        if kind=='fold':fs[ff[0]['group']]=4
        if kind=='membership':fit['0']['fitting_groups']['A'].append(ff[0]['group'])
        if kind=='digest':fit['0']['count_digest']='wrong'
        try:prepare(ff,fit,split,fs,False)
        except AssertionError:pass
        else:raise AssertionError('bad '+kind)
    for mean,low,label in ((3,2.5,'GROUP_SENSITIVITY_ROBUST_OBSTRUCTION'),(3,1,'COHORT_ONLY_OBSTRUCTION'),(1,0,'BOUND_UNRESOLVED')):
        d=dict(bootstrap=dict(summary=dict(mean_bound_fraction=str(mean),low_bound_fraction=str(low))));assert decision({'a':d,'b':d})==label
    return dict(source_reads=0,full_size_count_fit_projection=True,unknown_annotation_counts_retained=True,independent_exact_integer_resamples=True,JSON_roundtrip=True,role_fold_membership_digest_barriers=True,all_decision_levels=True,actual_source_frames_not_read=True)

def main(audit,qualify,cost):
    if qualify:
        checks=selfcheck();base.write(OUT+'/owned_pipeline_prequalification.json',checks);print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';start=time.monotonic();peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<300,'TIME_CAP';peak=max(peak,working_set());assert peak<1024**3,'MEMORY_CAP'
    if cost:
        # One full-size owned cost pass perphase. No native source access.
        costreg=base.load('data/metadata/E1539_owned_cost_registration.json');assert all(base.sha(p)==h for p,h in costreg['bindings'].items());assert not (ROOT/OUT/f'{ph}_cost_started.json').exists();base.write(OUT+f'/{ph}_cost_started.json',dict(source_reads=0,code_sha256=base.sha('tools/E1539.py')))
        try:
            args=fixture();owned_expected=[(len(rs),sum(r['K']-1 for r in rs),len({r['group'] for r in rs})) for rs in args[0].values()]
            with (ROOT/OUT/f'{ph}_owned_cost_progress.jsonl').open('x',encoding='utf8') as progress:
                def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
                result=evaluate(*args,audit,budget,checkpoint,owned_expected=owned_expected)
            size=len(encode(result));seconds=time.monotonic()-start;path=OUT+f'/{ph}_owned_cost_result.json.gz';base.write(path,result,True);maximum=None
            if audit:maximum=compare(result,base.readgz(OUT+'/producer_owned_cost_result.json.gz'))
            forecast=seconds*1.25+10;receipt=dict(status='PASS' if forecast<=240 and size<=32*1024**2 else 'PARKED_COST',seconds=seconds,forecast_seconds=forecast,result_bytes=size,peak_working_set_bytes=peak,source_reads=0,full_kernels=20,lines=2257,maximum_audit_delta=maximum,outputs={path:base.sha(path)});base.write(OUT+f'/{ph}_cost.json',receipt);print(json.dumps(receipt));return
        except BaseException as e:base.write(OUT+f'/{ph}_owned_cost_original_failure.json',dict(status='PARKED_OWNED_COST_FAILURE',error_type=type(e).__name__,error=str(e),source_reads=0,no_rerun=True));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1539.py','tools/E1539_interval.py','tools/E1539_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph]));consumed=[]
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            containers=[]
            for path,h in SOURCES[ph].items():
                budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();containers.append(json.loads(archive.read_once(path,h,cap=64*1024**2)))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            frames=dict(zip(base.VIEWS,containers[:2],strict=True));result=evaluate(frames,containers[2],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();result=json.loads(encode(result));maximum=None
        if audit:
            p=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={p:base.sha(p)};maximum=compare(result,base.readgz(p))
        assert len(encode(result))<=32*1024**2;p=OUT+f'/{ph}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise

if __name__=='__main__':main('--audit' in sys.argv,'--qualify' in sys.argv,'--cost' in sys.argv)
