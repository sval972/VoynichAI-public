"""Universal all-signed exogenous boundary-schedule repeat capacity."""
from fractions import Fraction as F
from itertools import product
from math import comb,prod
from hashlib import sha256
from pathlib import Path
import json,subprocess,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1539 as science
from tools.E1539_math import parts,multiply,fn
from tools.E1519_cost import working_set
base,archive,encode=science.base,science.archive,science.encode
I=science.I;SOURCES=science.SOURCES
OUT='results/E1543';PROTOCOL='experiments/E1543_SIGNED_BOUNDARY_CAPACITY_PROTOCOL.md';REG='data/metadata/E1543_registration.json'


def full_parameters(p):
    a,b=p['a'],p['b'];minus=min(1/(a*b),1/((1-a)*(1-b)));return p|dict(Lminus=minus,M=max(p['L'],minus))


def exact_upper(N,p):
    p=full_parameters(p);x=p['M']*abs(p['c']);assert x<=1
    return min(F(1),p['R0']+abs(p['H'])*p['M']*fn(N,x)/comb(N,2))


def numeric_parameters(p):
    a,b=[tuple(np.asarray(x) for x in p[k]) for k in ('a','b')];one=I.point(1.);d1=I.positive_mul(a,b);d2=I.positive_mul(I.sub(one,a),I.sub(one,b));v1=I.divide(one,d1);v2=I.divide(one,d2);minus=(np.minimum(v1[0],v2[0]),np.minimum(v1[1],v2[1]));M=(np.maximum(p['L'][0],minus[0]),np.maximum(p['L'][1],minus[1]));return p|dict(Lminus=I.pack(minus),M=I.pack(M))


def repeat_upper(N,p):
    assert 2<=N<=63;M=float(p['M'][1]);H=max(abs(x) for x in p['H']);c=max(abs(x) for x in p['c']);x=min(1.,float(I.positive_mul(I.point(M),I.point(c))[1]));polynomial=I.point(1.)
    for k in range(2,N):polynomial=I.positive_add(I.point(k),I.positive_mul(I.point(x),polynomial))
    addition=I.divide(I.positive_mul(I.positive_mul(I.point(M),I.point(H)),polynomial),I.point(comb(N,2)));return min(1.,float(I.positive_add(I.point(p['R0'][1]),addition)[1]))


def qualify():
    start=time.monotonic();counts=dict(matrix_entries=0,schedules=0,enclosures=0);flags=[0,1,2,3]
    for raw in ([4,1,1,4],[1,4,4,1],[1,1,1,1],[7,1,1,1],[1,7,1,1]):
        B=[F(x,sum(raw)) for x in raw];p=full_parameters(parts(B,flags));numeric=numeric_parameters({k:I.pack(I.exact(p[k])) for k in ('a','b','c','H','L','R0')})
        for N in range(2,7):
            assert F.from_float(repeat_upper(N,numeric))>=exact_upper(N,p);counts['enclosures']+=1
            for schedule in product((-p['Lminus'],F(),p['L']),repeat=N-1):
                assert time.monotonic()-start<90 and working_set()<256*1024**2
                Ks=[[[B[v]*(1+lam*((flags[u]>>1)-p['a'])*((flags[v]&1)-p['b'])) for v in range(4)] for u in range(4)] for lam in schedule]
                for K in Ks:
                    assert all(sum(row)==1 and min(row)>=0 for row in K)
                    assert all(sum(B[u]*K[u][v] for u in range(4))==B[v] for v in range(4))
                total=F()
                for i in range(N-1):
                    K=None
                    for j in range(i+1,N):
                        K=Ks[j-1] if K is None else multiply(K,Ks[j-1]);beta=prod(schedule[i:j])*p['c']**(j-i-1)
                        for u,v in product(range(4),repeat=2):assert K[u][v]==B[v]*(1+beta*((flags[u]>>1)-p['a'])*((flags[v]&1)-p['b']));counts['matrix_entries']+=1
                        pair=sum(B[u]*K[u][u] for u in range(4));assert pair==p['R0']+p['H']*beta;total+=pair
                assert total/comb(N,2)<=exact_upper(N,p);counts['schedules']+=1
    B=[F(1,8)]*8;flags=[0,1,2,3]*2;p=parts(B,flags);memory=F(3,4)+F(1,4)*sum(x*x for x in B);assert memory>exact_upper(2,p)
    # Pure inherited projection/serialization: new invented objects, no old run.
    frames,container,split,folds=science.fixture();prepared=[science.prepare(frames['ZL_EVA'],container['views']['ZL_EVA']['fits'],split,folds,audit) for audit in (False,True)];assert prepared[0]==prepared[1]
    boot=[science.exact_bootstrap({'g0':dict(gap_lower=1.),'g1':dict(gap_lower=4.)},1543000,audit) for audit in (False,True)];assert boot[0]==boot[1];science.compare(boot[0],json.loads(encode(boot[0])))
    assert time.monotonic()-start<90 and working_set()<256*1024**2
    return dict(status='PASS',source_payload_reads=0,counts=counts,seconds=time.monotonic()-start,word_identity_memory_exceeds_bound=True,mixed_sign_schedules=True,fullsize_projection_inherited=True,original_fractions_and_group_resampling=True,continuum_proof='Rank-one identity plus termwise absolute-product bound, not a finite schedule search')


def view(frame,fits,split,folds,audit,seed,budget,checkpoint):
    rows,prepared=science.prepare(frame,fits,split,folds,audit);kernels={}
    for fold,data in prepared.items():
        kernels[str(fold)]={}
        for z in ('A','B'):
            budget();b=science.old.ProfileLaw(data['counts'],data['classes'][z],sorted(base.ALPHABET),True);initial,first,body,letters=science.kernel(b);one=I.absorption(initial,first,body,letters,1,audit,budget);two=I.absorption(initial,first,body,letters,2,audit,budget);p=numeric_parameters(I.coefficients(one,two,initial,letters,audit));record=dict(prior_exact=str(data['prior']),fit=data['fit'],ordinary_mass=one,collision_mass=two,coefficients=p,repeat_probability_upper={str(N):repeat_upper(N,p) for N in range(2,64)});kernels[str(fold)][z]=record;checkpoint(dict(stage='SIGNED_CLASS_BOUND_COMPLETE',fold=fold,label=z,record=record))
    groups={};output=[]
    for row in rows:
        budget();f=row['fold'];p=prepared[f]['prior'];terms=[I.positive_mul(I.exact(prior),I.point(kernels[str(f)][z]['repeat_probability_upper'][str(row['words'])])) for prior,z in ((p,'A'),(1-p,'B'))];upper=float(I.positive_mul(I.point(row['pairs']),I.positive_add(*terms))[1]);g=groups.setdefault(row['group'],dict(pairs=0,observed_repeats=0,upper_expected_repeats=0.,lines=0));g['pairs']+=row['pairs'];g['observed_repeats']+=row['observed_repeats'];g['upper_expected_repeats']=float(np.nextafter(g['upper_expected_repeats']+upper,np.inf));g['lines']+=1;output.append(row|dict(upper_expected_repeats=upper))
    for g in groups.values():
        gap=1000*(F(g['observed_repeats'])-F.from_float(g['upper_expected_repeats']))/g['pairs'];g['gap_lower']=science.float_lower(gap);g['gap_bound_fraction']=str(gap);g['observed_rate']=float(F(1000*g['observed_repeats'],g['pairs']));g['upper_expected_rate']=float(I.divide(I.positive_mul(I.point(1000),I.point(g['upper_expected_repeats'])),I.point(g['pairs']))[1])
    return dict(rows=output,groups=groups,kernels=kernels,bootstrap=science.exact_bootstrap(groups,seed,audit),support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),groups=len(groups),pairs=sum(r['pairs'] for r in rows)),claim='ALLcoherent signed exogenous position-varying q/y factors; same original B/prior/stationary start; no table or schedule fit')


def main(audit,owned):
    if owned:
        base.write(OUT+'/owned_started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1543.py')))
        try:r=qualify();base.write(OUT+'/owned_qualification.json',r);print(json.dumps(r));return
        except BaseException as e:base.write(OUT+'/owned_original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0,no_rerun=True));raise
    ph='auditor' if audit else 'producer';reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1543.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    start=time.monotonic();peak=0;consumed=[];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph]))
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180,'TIME_CAP';peak=max(peak,working_set());assert peak<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            containers=[]
            for path,h in SOURCES[ph].items():budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();containers.append(json.loads(archive.read_once(path,h,cap=64*1024**2)))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];views={v:view(frame,containers[2]['views'][v]['fits'],split,folds,audit,1543000+i*10000,budget,lambda r:checkpoint(r|dict(view=v))) for i,(v,frame) in enumerate(zip(base.VIEWS,containers[:2],strict=True))}
            assert [(d['support']['lines'],d['support']['tailwords'],d['support']['groups']) for d in views.values()]==[(682,5000,43),(1575,12676,45)]
        mean=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in views.values());robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in views.values());outcome=('GROUP_SENSITIVITY_ROBUST_SIGNED_OBSTRUCTION' if robust else 'COHORT_SIGNED_BOUNDARY_REPEAT_OBSTRUCTION') if mean else 'SIGNED_BOUND_UNRESOLVED';result=json.loads(encode(dict(outcome=outcome,views=views,no_table_strength_schedule_fit=True)))
        budget();assert len(encode(result))<=32*1024**2;maximum=None
        if audit:
            p=OUT+'/producer.json.gz';r=base.load(OUT+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={p:base.sha(p)};maximum=science.compare(result,base.readgz(p))
        p=OUT+f'/{ph}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=outcome,freeze_commit=freeze,seconds=time.monotonic()-start,peak_working_set_bytes=peak,sources_consumed=consumed,outputs={p:base.sha(p)},maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--owned' in sys.argv)
