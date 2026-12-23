"""E1528: new owned scope, correct absolute/relative archived invariant. E1527 stays closed."""
from collections import Counter,defaultdict
from fractions import Fraction as Fr
from hashlib import sha256
from itertools import product
from math import exp,fsum,log,log1p,isfinite
from pathlib import Path
import json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.E1520 import base,archive,encode,compare
from tools.E1519_cost import working_set
OUT='results/E1528';REG='data/metadata/E1528_registration.json';PROTOCOL='experiments/E1528_CROSS_LINE_PROFILE_SCALE_PROTOCOL.md'
SOURCE='results/E1505/producer.json.gz';SOURCE_SHA='6c90e4254171e4a5e674878bf21326eecfec304ca65958431e924328c3a4294d';LN2=log(2);SCALES=('line','page','group');CONTRASTS=('page_line','group_page','group_line')


def lse(xs,audit=False):
    a,b=xs
    if audit:return max(a,b)+log1p(exp(-abs(a-b)))
    m=max(xs);return m+log(fsum(exp(x-m) for x in xs))


def density(rows,lp,scale,audit):
    cells=defaultdict(list)
    for r in rows:cells[r['source_index'] if scale=='line' else r[scale]].append(r)
    if not audit:return fsum(lse([lp[z]+fsum(r['component_log_density'][z] for r in rs) for z in (0,1)]) for rs in cells.values())
    total=[]
    for rs in cells.values():
        posterior=list(lp)
        for r in rs:
            weights=[p+x for p,x in zip(posterior,r['component_log_density'],strict=True)];increment=lse(weights,True);total.append(increment);posterior=[x-increment for x in weights]
    return fsum(total)


def project(d,split,folds,audit,budget,checkpoint):
    flags=[r['flags'] for r in d['features']];rows=[];maxerror=0.;seen=set();loci=set();groupfold={}
    for row in d['rows']:
        budget();g=row['group'];f=row['fold'];assert split[g]['split']=='train' and row['page'] in split[g]['pages'] and f==folds[g] and row.get('analysis_role','train')=='train'
        assert g not in groupfold or groupfold[g]==f;groupfold[g]=f
        assert row['source_index'] not in seen and row['locus'] not in loci;seen.add(row['source_index']);loci.add(row['locus'])
        fit=d['fits'][str(f)];p=Fr(fit['prior_exact']);members=[h for xs in fit['fitting_groups'].values() for h in xs];assert 0<p<1 and g not in members and all(split[h]['split']=='train' and folds[h]!=f for h in members);lp=[log(float(p)),log(1-float(p))];states=row['states'];n=len(states);assert 2<=n<=63 and len(row['lengths'])==n
        assert all(d['features'][s]['length']==length for s,length in zip(states,row['lengths'],strict=True));cs=[];counts=Counter((flags[a]>>1,flags[b]&1) for a,b in zip(states,states[1:]));assert sum(counts.values())==n-1
        for z,label in enumerate(('A','B')):
            F=fit['F'][label];assert len(F)==2 and all(len(x)==2 and all(isfinite(v) and v>0 for v in x) for x in F)
            edge=fsum(m*log(F[y][q]) for (y,q),m in counts.items()) if audit else fsum(log(F[flags[a]>>1][flags[b]&1]) for a,b in zip(states,states[1:]))
            cs.append(row['log_word_class_weights'][z]-lp[z]+edge)
        current=lse([p+x for p,x in zip(lp,cs,strict=True)],audit);baseline=lse(row['log_word_class_weights'],audit);original_ratio=row['scores']['full'][1]*LN2;original=original_ratio+baseline;error=abs(current-baseline-original_ratio);assert error<=1e-9,(row['source_index'],error);maxerror=max(error,maxerror)
        r={k:row[k] for k in ('source_index','locus','page','group','fold','tail_digest')};r.update(words=n,component_log_density=cs,original_line_log_density=original,original_ratio_log_gain=original_ratio,baseline_log_density=baseline,prior_exact=str(p));rows.append(r);checkpoint(dict(stage='LINE_RECONSTRUCTED',row=r))
    pages=defaultdict(list)
    for r in rows:pages[r['page']].append(r)
    informative=[p for p,rs in pages.items() if len(rs)>=2 and sum(abs(r['component_log_density'][0]-r['component_log_density'][1])>1e-9 for r in rs)>=2];groups=sorted({r['group'] for p in informative for r in pages[p]})
    support=dict(lines=len(rows),tail_words=sum(r['words'] for r in rows),groups=len(groupfold),pages=len(pages),informative_pages=informative,informative_groups=groups,passes=len(informative)>=20 and len(groups)>=15)
    return dict(rows=rows,support=support,maximum_original_line_error=maxerror,fits=d['fits'])


def analyze(projected,audit,seed,budget,checkpoint):
    groups=defaultdict(list)
    for r in projected['rows']:groups[r['group']].append(r)
    output={};bs={k:[] for k in CONTRASTS}
    for g,rs in sorted(groups.items()):
        budget();assert len({r['prior_exact'] for r in rs})==1;p=float(Fr(rs[0]['prior_exact']));lp=[log(p),log(1-p)];scores={k:density(rs,lp,k,audit) for k in SCALES};words=sum(r['words'] for r in rs);gains={k:(scores[a]-scores[b])/LN2 for k,(a,b) in zip(CONTRASTS,(('page','line'),('group','page'),('group','line')),strict=True)};assert abs(gains['group_line']-gains['page_line']-gains['group_page'])<1e-8
        for k in bs:bs[k].append(dict(group=g,glyphs=words,gain_bits=gains[k]))
        output[g]=dict(words=words,lines=len(rs),pages=len({r['page'] for r in rs}),log_densities=scores,gain_bits=gains);checkpoint(dict(stage='GROUP_SCORED',group=g,values=output[g]))
    sampler=base.reference_bootstrap if audit else base.bootstrap;boot={}
    for k,gs in bs.items():
        boot[k]=sampler(gs,seed);boot[k]['summary']['negative_groups']=sum(x['gain_bits']/x['glyphs'] < -1e-10 for x in gs)
    return projected|dict(groups=output,bootstrap=boot)


def decision(views):
    ss=[r['bootstrap']['page_line']['summary'] for r in views.values()]
    if all(s['mean']>.01 and s['low']>0 for s in ss):return 'PAGE_SHARED_DIRECTED_PROFILE_PREFERRED'
    if all(s['mean']<-.01 and s['high']<0 for s in ss):return 'LINE_RESET_DIRECTED_PROFILE_PREFERRED'
    if all(s['low']>=-.01 and s['high']<=.01 for s in ss):return 'SMALL_PAGE_LINE_PROFILE_GAP'
    return 'UNRESOLVED'


def selfcheck():
    import copy
    p=Fr(2,5);priors=[p,1-p];laws=[[Fr(x,10) for x in (4,1,2,3)],[Fr(x,10) for x in (1,4,3,2)]];tables=[]
    for bs in laws:
        y=sum(bs[i] for i in range(4) if i>>1);q=sum(bs[i] for i in range(4) if i&1);tables.append([[1+Fr(1,2)*(i-y)*(j-q) for j in range(2)] for i in range(2)])
    fit=dict(prior_exact='2/5',F={z:[[float(x) for x in xs] for xs in t] for z,t in zip(('A','B'),tables,strict=True)},fitting_groups=dict(A=['fitA'],B=['fitB']),count_digest='owned',class_digests=dict(A='ownedA',B='ownedB'))
    split={g:dict(split='train',pages=['p']) for g in ('g','fitA','fitB')};folds=dict(g=0,fitA=1,fitB=2);records=[];expected=[]
    for a,b in product(range(4),repeat=2):
        bs=[laws[z][a]*laws[z][b] for z in (0,1)];cs=[bs[z]*tables[z][a>>1][b&1] for z in (0,1)];baseline=sum(ps*x for ps,x in zip(priors,bs,strict=True));numerator=sum(ps*x for ps,x in zip(priors,cs,strict=True));ratio=log(float(numerator/baseline));i=len(records)
        records.append(dict(source_index=i,locus='owned.'+str(i),page='p',group='g',fold=0,states=[a,b],lengths=[2,2],tail_digest='owned'+str(i),scores=dict(full=[0,ratio/LN2,0]),log_word_class_weights=[log(float(ps*x)) for ps,x in zip(priors,bs,strict=True)]));expected.append([log(float(x)) for x in cs])
    d=dict(features=[dict(flags=f,length=2) for f in range(4)],rows=records,fits={'0':fit});outputs=[]
    for audit in (False,True):
        result=project(d,split,folds,audit,lambda:None,lambda r:None)
        assert max(abs(x-y) for r,xs in zip(result['rows'],expected,strict=True) for x,y in zip(r['component_log_density'],xs,strict=True))<1e-12
        outputs.append(analyze(result,audit,1527000,lambda:None,lambda r:None))
    error=compare(*outputs)[0];compare(outputs[0],json.loads(encode(outputs[0])))
    wrong=copy.deepcopy(d);wrong['rows'][0]['scores']['full'][1]=(wrong['rows'][0]['scores']['full'][1]*LN2+lse(wrong['rows'][0]['log_word_class_weights']))/LN2
    try:project(wrong,split,folds,False,lambda:None,lambda r:None)
    except AssertionError:pass
    else:raise AssertionError('absolute-vs-relative negative control missed')
    for kind in ('role','split','fold','fitting_leak','fitting_fold'):
        x=copy.deepcopy(d);sp=copy.deepcopy(split);fs=dict(folds)
        if kind=='role':x['rows'][0]['analysis_role']='validation'
        if kind=='split':sp['g']['split']='validation'
        if kind=='fold':x['rows'][0]['fold']=1
        if kind=='fitting_leak':x['fits']['0']['fitting_groups']['A'].append('g')
        if kind=='fitting_fold':fs['fitA']=0
        try:project(x,sp,fs,False,lambda:None,lambda r:None)
        except (AssertionError,KeyError):pass
        else:raise AssertionError('barrier accepted '+kind)
    return dict(exact_ratio_schema_pairs=16,absolute_score_negative_control=True,component_density_reconstruction=True,independent_prequential_bootstrap_replay=True,full_native_JSON_roundtrip=True,role_fold_fit_barriers=True,maximum_delta=error,inherited_finite_1024_normalization_not_rerun=True)


def evaluate(container,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={v:project(container['views'][v],split,folds,audit,budget,lambda r:checkpoint(r|dict(view=v))) for v in base.VIEWS}
    assert [(r['support']['lines'],r['support']['tail_words'],r['support']['groups']) for r in ready.values()]==[(682,5000,43),(1575,12676,45)]
    if not all(r['support']['passes'] for r in ready.values()):return dict(outcome='UNASSESSABLE_PAGE_PROFILE_SUPPORT',views=ready)
    views={v:analyze(r,audit,1527000+10000000*i,budget,lambda row:checkpoint(row|dict(view=v))) for i,(v,r) in enumerate(ready.items())};return dict(outcome=decision(views),views=views)


def main(audit,qualify):
    if qualify:
        start=time.monotonic();checks=selfcheck();assert time.monotonic()-start<120 and working_set()<1024**3;base.write(OUT+'/owned_qualification.json',checks|dict(source_reads=0,seconds=time.monotonic()-start));print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);assert reg['sources']=={SOURCE:SOURCE_SHA} and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1528.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources={SOURCE:SOURCE_SHA}));start=time.monotonic();consumed=[];peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<120,'TIME_CAP';size=working_set();peak=max(peak,size);assert size<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            budget();consumed.append(SOURCE);journal.write(json.dumps(dict(path=SOURCE,sha256=SOURCE_SHA))+'\n');journal.flush();container=json.loads(archive.read_once(SOURCE,SOURCE_SHA,cap=8*1024**2))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<8*1024**2
            result=evaluate(container,audit,budget,checkpoint)
        budget();maximum=None
        # Native output must survive the same JSON representation as the saved producer.
        result=json.loads(encode(result))
        if audit:
            p=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={p:base.sha(p)};maximum=compare(result,base.readgz(p))
        assert len(encode(result))<16*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={output:base.sha(output)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--qualify' in sys.argv)
