"""Test fixed empirical-word marginal control within sequential repeat envelope."""
from fractions import Fraction as F
from hashlib import sha256
from math import inf,nextafter
from pathlib import Path
import copy,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1547 as previous,E1549_core as core
from tools.E1519_cost import working_set
science=previous.science;base,archive,encode,I=science.base,science.archive,science.encode,science.I
SOURCES=previous.SOURCES;OUT='results/E1549';REG='data/metadata/E1549_registration.json';PROTOCOL='experiments/E1549_EMPIRICAL_MARGINAL_ENVELOPE_PROTOCOL.md'


def view(frame,fits,lexfits,split,folds,audit,seed,budget,checkpoint):
    original,prepared=science.prepare(frame,fits,split,folds,audit);raw={r['source_index']:r for r in frame};profiles={};certificates={}
    for f,d in prepared.items():
        source=lexfits[str(f)];cert=previous.check_lexical_fit(d['fit'],source);models={z:science.old.ProfileLaw(d['counts'],d['classes'][z],sorted(base.ALPHABET),audit) for z in ('A','B')};profiles[f]=core.Profiles(models,d['prior'],d['classes'],cert['unseen_gate'],audit,budget);certificates[str(f)]=dict(original_fit_identity={k:source[k] for k in ('prior_exact','fitting_groups','count_digest','class_digests')},frozen_lexical_certificate=cert,six_profile_certificate=profiles[f].certificate);checkpoint(dict(stage='SIX_PROFILE_COMPLETE',fold=f,record=certificates[str(f)]))
    groups={};rows=[]
    for r in original:
        budget();result=core.tail(raw[r['source_index']]['line'].split(' ')[1:],profiles[r['fold']],audit,budget);g=groups.setdefault(r['group'],dict(lines=0,opportunities=0,observed_repeat_events=0,upper_expected={name:0. for name in ('four','count50','six')}));g['lines']+=1;g['opportunities']+=result['opportunities'];g['observed_repeat_events']+=result['observed_repeat_events']
        for name,up in result['upper_expected'].items():
            if up:g['upper_expected'][name]=nextafter(g['upper_expected'][name]+up,inf)
        rows.append(r|result);checkpoint(dict(source_index=r['source_index'],group=r['group'],opportunities=result['opportunities'],observed_repeat_events=result['observed_repeat_events'],upper_expected=result['upper_expected']))
    for g in groups.values():
        g['observed_rate']=float(F(1000*g['observed_repeat_events'],g['opportunities']));g['upper_expected_rates']={}
        for name,up in g['upper_expected'].items():
            gap=1000*(F(g['observed_repeat_events'])-F.from_float(up))/g['opportunities'];g[name+'_gap_bound_fraction']=str(gap);g[name+'_gap_lower']=science.float_lower(gap);g['upper_expected_rates'][name]=float(I.divide(I.positive_mul(I.point(1000),I.point(up)),I.point(g['opportunities']))[1]) if up else 0.
        g['gap_lower']=g['six_gap_lower'];g['gap_bound_fraction']=g['six_gap_bound_fraction'];assert g['upper_expected']['six']>=max(g['upper_expected']['four'],g['upper_expected']['count50'])
    diagnostics={name:float(sum((F.from_float(g[name+'_gap_lower']) for g in groups.values()),F())/len(groups)) for name in ('four','count50','six')}
    return dict(rows=rows,groups=groups,fits=certificates,bootstrap=science.exact_bootstrap(groups,seed,audit),diagnostic_mean_gaps=diagnostics,support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),groups=len(groups),opportunities=sum(r['opportunities'] for r in rows)),claim='Six fixed fullword profiles, first/currentq given, arbitraryhistorypolicy; COUNT50changeswordmarginal with fixed HALF empirical recipe, no fittedweight')


def evaluate(frames,container,lexcontainer,split,folds,audit,budget,checkpoint,expected=None):
    views={v:view(frames[v],container['views'][v]['fits'],lexcontainer['views'][v]['fits'],split,folds,audit,1549000+i*10000,budget,lambda r:checkpoint(r|dict(view=v))) for i,v in enumerate(base.VIEWS)};shape=[(d['support']['lines'],d['support']['tailwords'],d['support']['groups']) for d in views.values()];assert shape==(expected if expected is not None else [(682,5000,43),(1575,12676,45)])
    if expected is None:
        for v,old in (('ZL_EVA',12.826411755785447),('IT_EVA',13.841074752841477)):assert abs(views[v]['diagnostic_mean_gaps']['four']-old)<1e-8
        assert [d['support']['opportunities'] for d in views.values()]==[4318,11101]
    means=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in views.values());robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in views.values());outcome=('GROUP_ROBUST_SIX_PROFILE_REPEAT_OBSTRUCTION' if robust else 'COHORT_SIX_PROFILE_REPEAT_OBSTRUCTION') if means else 'SIX_PROFILE_ENVELOPE_UNRESOLVED';return dict(outcome=outcome,views=views,empirical_weight_exact='1/2',no_new_fit=True,marginal_wordlaw_deliberately_changed=True,no_predictive_or_generation_acceptance=True)


def qualify():
    controls=core.selfcheck();frames,container,split,folds=science.fixture();lex=dict(views={})
    for v,data in container['views'].items():
        fits={}
        for f,fit in data['fits'].items():
            fits[f]=copy.deepcopy(fit);p=float(F(fit['prior_exact']));fits[f]['lexical']=dict(unseen_gate=.5,bias=0.,prior=p,gate_mean=p,normalizers=[1.,1.])
        lex['views'][v]=dict(fits=fits)
    expected=[(len(rs),sum(r['K']-1 for r in rs),len({r['group'] for r in rs})) for rs in frames.values()];outputs=[];receipts=[]
    for audit in (False,True):
        start=time.monotonic();peak=0
        def budget():
            nonlocal peak
            assert time.monotonic()-start<90,'OWNED_TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'OWNED_MEMORY_CAP'
        result=evaluate(frames,container,lex,split,folds,audit,budget,lambda r:None,expected=expected);size=len(encode(result));assert size<=32*1024**2;budget();outputs.append(result);receipts.append(dict(auditor=audit,seconds=time.monotonic()-start,result_bytes=size,peak_working_set_bytes=peak))
    maximum=science.compare(*outputs);science.compare(outputs[0],json.loads(encode(outputs[0])))
    fit=container['views']['ZL_EVA']['fits']['0'];wrong=copy.deepcopy(lex['views']['ZL_EVA']['fits']['0']);wrong['class_digests']['A']='0'*64
    try:previous.check_lexical_fit(fit,wrong)
    except AssertionError:pass
    else:raise AssertionError('classdigest')
    try:science.prepare([dict(frames['ZL_EVA'][0],analysis_role='val')],container['views']['ZL_EVA']['fits'],split,folds,False)
    except AssertionError:pass
    else:raise AssertionError('protected role')
    return dict(status='PASS',source_payload_reads=0,controls=controls,fullsize_receipts=receipts,maximum_audit_delta=maximum,source_role_and_classdigest_refusal=True,all_target_and_group_denominators_preserved=True,fullgroup_fraction_JSON_replay=True,old_qualification_or_worker_not_rerun=True)


def main(audit,owned):
    if owned:
        base.write(OUT+'/owned_started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1549.py'),core_sha256=base.sha('tools/E1549_core.py')))
        try:r=qualify();base.write(OUT+'/owned_qualification.json',r);print(json.dumps(r));return
        except BaseException as e:base.write(OUT+'/owned_original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0,no_rerun=True));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());ph='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1549.py','tools/E1549_core.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    start=time.monotonic();peak=0;consumed=[];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph]))
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180,'TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            containers=[]
            for path,h in SOURCES[ph].items():budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();containers.append(json.loads(archive.read_once(path,h,cap=64*1024**2)))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(dict(zip(base.VIEWS,containers[:2],strict=True)),containers[2],containers[3],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();result=json.loads(encode(result));assert len(encode(result))<=32*1024**2;maximum=None
        if audit:
            p=OUT+'/producer.json.gz';r=base.load(OUT+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={p:base.sha(p)};maximum=science.compare(result,base.readgz(p))
        p=OUT+f'/{ph}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--owned' in sys.argv)
