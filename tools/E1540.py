"""All glyph-budget laws: conditioned independent word profiles, fixed N/G."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from math import inf,nextafter
from pathlib import Path
import copy,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1539 as science,E1540_interval as core
from tools.E1519_cost import working_set
base,archive,encode,compare=science.base,science.archive,science.encode,science.compare
OUT='results/E1540';REG='data/metadata/E1540_registration.json';PROTOCOL='experiments/E1540_GLYPH_BUDGET_REPEAT_CAPACITY_PROTOCOL.md';SOURCES=science.SOURCES

def prepare(frame,fits,split,folds,audit):
    rows,prepared=science.prepare(frame,fits,split,folds,audit);by={r['source_index']:r for r in frame}
    for r in rows:
        raw=by[r['source_index']];r['G']=raw['glyphs']-len(raw['line'].split(' ')[0]) if audit else sum(len(w) for w in raw['line'].split(' ')[1:]);assert r['G']>=r['words']
    return rows,prepared

def view(rows,prepared,audit,seed,budget,checkpoint):
    G=max(r['G'] for r in rows);N=max(r['words'] for r in rows);assert G<=256 and N<=63;kernels={}
    for f,data in prepared.items():
        kernels[str(f)]={};needed=sorted({(r['words'],r['G']) for r in rows if r['fold']==f})
        for z in ('A','B'):
            budget();b=science.old.ProfileLaw(data['counts'],data['classes'][z],sorted(base.ALPHABET),True);initial,first,body,letters=science.kernel(b);A=core.by_length(initial,first,body,letters,1,G,audit,budget);C=core.by_length(initial,first,body,letters,2,G,audit,budget);Z=core.powers(A,N,G,audit,budget);assert sum(x.nbytes for pair in (A,C,Z) for x in pair)<=64*1024**2
            values={f'{n},{g}':core.conditional(n,g,C,Z,audit) for n,g in needed};record=dict(fit=data['fit'],Nmax=N,Gmax=G,ordinary_length_mass=core.I.pack(A),collision_length_mass=core.I.pack(C),conditional_pair_probabilities=values,coefficient_table_shape=list(Z[0].shape),coefficient_table_stored=False,table_description='Derived working table; retained length intervals and pertarget numerator/denominator/probability enclosures are the result certificates',arbitrary_budget_class_weights=True);kernels[str(f)][z]=record;checkpoint(dict(stage='CLASS_BUDGET_BOUND_COMPLETE',fold=f,label=z,record=record))
    output=[];groups={}
    for r in rows:
        budget();key=f"{r['words']},{r['G']}";uppers={z:kernels[str(r['fold'])][z]['conditional_pair_probabilities'][key]['probability'][1] for z in ('A','B')};cap=max(uppers.values());upper=float(core.mul(core.I.point(r['pairs']),core.I.point(cap))[1]);g=groups.setdefault(r['group'],dict(lines=0,pairs=0,observed_repeats=0,upper_expected_repeats=0.));g['lines']+=1;g['pairs']+=r['pairs'];g['observed_repeats']+=r['observed_repeats'];g['upper_expected_repeats']=nextafter(g['upper_expected_repeats']+upper,inf) if upper else g['upper_expected_repeats'];output.append(r|dict(component_repeat_upper=uppers,upper_expected_repeats=upper))
    for g in groups.values():
        gap=1000*(F(g['observed_repeats'])-F.from_float(g['upper_expected_repeats']))/g['pairs'];g['gap_bound_fraction']=str(gap);g['gap_lower']=science.float_lower(gap);g['observed_rate']=float(F(1000*g['observed_repeats'],g['pairs']));g['upper_expected_rate']=float(core.I.divide(core.mul(core.I.point(1000),core.I.point(g['upper_expected_repeats'])),core.I.point(g['pairs']))[1]) if g['upper_expected_repeats'] else 0.
    boot=science.exact_bootstrap(groups,seed,audit);return dict(rows=output,groups=groups,kernels=kernels,bootstrap=boot,support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),tailglyphs=sum(r['G'] for r in rows),groups=len(groups),pairs=sum(r['pairs'] for r in rows),Gmax=G,Nmax=N),claim='Fixed Bprofiles conditioned N/G, arbitrary budget and posterior class weights; no budgetfit/fullgenerator acceptance')

def decision(views):
    if all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in views.values()):
        return 'GROUP_SENSITIVITY_ROBUST_BUDGET_OBSTRUCTION' if all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in views.values()) else 'COHORT_BUDGET_ONLY_REPEAT_OBSTRUCTION'
    return 'BUDGET_BOUND_UNRESOLVED'

def evaluate(frames,fitcontainers,split,folds,audit,budget,checkpoint,owned_expected=None):
    ready={v:prepare(frames[v],fitcontainers['views'][v]['fits'],split,folds,audit) for v in base.VIEWS};observed=[(len(rs),sum(r['words'] for r in rs),len({r['group'] for r in rs})) for rs,_ in ready.values()];assert observed==(owned_expected if owned_expected is not None else [(682,5000,43),(1575,12676,45)])
    if any(max(r['G'] for r in rs)>256 or max(r['words'] for r in rs)>63 for rs,_ in ready.values()):return dict(outcome='UNASSESSABLE_GEOMETRY',views={v:dict(rows=rs) for v,(rs,_) in ready.items()})
    views={v:view(*d,audit,1540000+10000*i,budget,lambda r:checkpoint(r|dict(view=v))) for i,(v,d) in enumerate(ready.items())};return dict(outcome=decision(views),views=views,no_budget_fit_or_class_selection=True,supplied='N and total typed noninitial-tail G ONLY, not perwordL/wordbag/fullletterstream; no width or generation claim')

def fixture():
    frames,container,split,folds=science.fixture();bank=('aa','qa','ay','qy','aaa','a')
    for v,rows in frames.items():
        for i,r in enumerate(rows):
            ws=[bank[(i+j)%len(bank)] for j in range(r['K']-1)]
            if i==0:ws=['aaaa']*62+['aaaaaaaa']
            r['line']='o '+' '.join(ws);r['K']=len(ws)+1;r['glyphs']=1+sum(map(len,ws))
        for f in range(5):
            fit=container['views'][v]['fits'][str(f)];counts=Counter(w for r in rows if r['fold']!=f for w in r['line'].split(' ')[1:]);classes={z:Counter(w for r in rows if r['group'] in fit['fitting_groups'][z] for w in r['line'].split(' ')[1:]) for z in ('A','B')};fit['count_digest']=sha256(encode(counts)).hexdigest();fit['class_digests']={z:sha256(encode(c)).hexdigest() for z,c in classes.items()}
    return frames,container,split,folds

def selfcheck():
    frames,container,split,folds=fixture();a,b=[prepare(frames['ZL_EVA'],container['views']['ZL_EVA']['fits'],split,folds,audit) for audit in (False,True)];assert a==b and max(r['G'] for r in a[0])==256 and max(r['words'] for r in a[0])==63
    assert sum(r['G'] for r in a[0])==sum(r['glyphs']-len(r['line'].split(' ')[0]) for r in frames['ZL_EVA'])
    gs={'g0':dict(gap_lower=.25),'g1':dict(gap_lower=3.5)};boots=[science.exact_bootstrap(gs,1540000,audit) for audit in (False,True)];assert boots[0]==boots[1];compare(boots[0],json.loads(encode(boots[0])))
    for mean,low,outcome in ((3,2.5,'GROUP_SENSITIVITY_ROBUST_BUDGET_OBSTRUCTION'),(3,1,'COHORT_BUDGET_ONLY_REPEAT_OBSTRUCTION'),(1,-1,'BUDGET_BOUND_UNRESOLVED')):
        d=dict(bootstrap=dict(summary=dict(mean_bound_fraction=str(mean),low_bound_fraction=str(low))));assert decision({'a':d,'b':d})==outcome
    bad=copy.deepcopy(frames);bad['ZL_EVA'][0]['analysis_role']='validation'
    try:prepare(bad['ZL_EVA'],container['views']['ZL_EVA']['fits'],split,folds,False)
    except AssertionError:pass
    else:raise AssertionError('protectedrole')
    return dict(source_reads=0,fullsize_projection_2257lines=True,word1_excluded_from_G=True,G256_N63_fixture=True,original_group_counts_digests_isolation=True,inherited_exact_group_certificates=True,decision_directions_and_JSON=True,wrong_role_refused=True)

def main(audit,qualify,cost):
    if qualify:
        checks=selfcheck();base.write(OUT+'/owned_pipeline_prequalification.json',checks);print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';start=time.monotonic();peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<300,'TIME_CAP';peak=max(peak,working_set());assert peak<1024**3,'MEMORY_CAP'
    if cost:
        reg=base.load('data/metadata/E1540_owned_cost_registration.json');assert all(base.sha(p)==h for p,h in reg['bindings'].items());base.write(OUT+f'/{ph}_cost_started.json',dict(source_reads=0,code_sha256=base.sha('tools/E1540.py')))
        try:
            args=fixture();expected=[(len(rs),sum(r['K']-1 for r in rs),len({r['group'] for r in rs})) for rs in args[0].values()]
            with (ROOT/OUT/f'{ph}_owned_cost_progress.jsonl').open('x',encoding='utf8') as progress:
                def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
                result=evaluate(*args,audit,budget,checkpoint,owned_expected=expected)
            size=len(encode(result));seconds=time.monotonic()-start;p=OUT+f'/{ph}_owned_cost_result.json.gz';base.write(p,result,True);maximum=compare(result,base.readgz(OUT+'/producer_owned_cost_result.json.gz')) if audit else None;forecast=seconds*1.25+10;receipt=dict(status='PASS' if forecast<=240 and size<=32*1024**2 else 'PARKED_COST',seconds=seconds,forecast_seconds=forecast,result_bytes=size,peak_working_set_bytes=peak,source_reads=0,full_kernels=20,lines=2257,Gmax=256,Nmax=63,maximum_audit_delta=maximum,outputs={p:base.sha(p)});base.write(OUT+f'/{ph}_cost.json',receipt);print(json.dumps(receipt));return
        except BaseException as e:base.write(OUT+f'/{ph}_owned_cost_original_failure.json',dict(status='PARKED_OWNED_COST_FAILURE',error_type=type(e).__name__,error=str(e),source_reads=0,no_rerun=True));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1540.py','tools/E1540_interval.py','tools/E1540_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph]));consumed=[]
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            containers=[]
            for path,h in SOURCES[ph].items():budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();containers.append(json.loads(archive.read_once(path,h,cap=64*1024**2)))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(dict(zip(base.VIEWS,containers[:2],strict=True)),containers[2],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();result=json.loads(encode(result));maximum=None
        if audit:
            p=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={p:base.sha(p)};maximum=compare(result,base.readgz(p))
        assert len(encode(result))<=32*1024**2;p=OUT+f'/{ph}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise

if __name__=='__main__':main('--audit' in sys.argv,'--qualify' in sys.argv,'--cost' in sys.argv)
