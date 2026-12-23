"""Word-scaffold information budget, no new fits or full-word-model rescue."""
from fractions import Fraction as F
from hashlib import sha256
from math import inf,nextafter
from pathlib import Path
import copy,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1549 as fixed,E1559_core as core
from tools.E1519_cost import working_set
science,base,archive,encode,I=fixed.science,fixed.base,fixed.archive,fixed.encode,fixed.I
SOURCES=fixed.SOURCES;OUT='results/E1559';REG='data/metadata/E1559_registration.json';PROTOCOL='experiments/E1559_WORD_SCAFFOLD_BOUND_PROTOCOL.md'


def decision(views):
    means=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in views.values());robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in views.values())
    return ('GROUP_ROBUST_SCAFFOLD_BODY_OBSTRUCTION' if robust else 'COHORT_SCAFFOLD_BODY_OBSTRUCTION') if means else 'SCAFFOLD_BODY_OBSTRUCTION_UNRESOLVED'


def view(frame,fits,lexfits,split,folds,audit,seed,budget,checkpoint):
    original,prepared=science.prepare(frame,fits,split,folds,audit);raw={r['source_index']:r for r in frame};profiles={};certs={};limit=max(len(w) for r in frame for w in r['line'].split(' ')[1:])
    for f,d in prepared.items():
        cert=fixed.previous.check_lexical_fit(d['fit'],lexfits[str(f)]);models={z:science.old.ProfileLaw(d['counts'],d['classes'][z],sorted(base.ALPHABET),audit) for z in ('A','B')};six=fixed.core.Profiles(models,d['prior'],d['classes'],cert['unseen_gate'],audit,budget);profiles[f]=core.Scaffold(six,limit,audit,budget)
        certs[str(f)]=dict(original_fit_identity={k:d['fit'][k] for k in ('prior_exact','fitting_groups','count_digest','class_digests')},frozen_lexical_certificate=cert,six_profile_certificate=six.certificate,scaffold_certificate={k:v for k,v in profiles[f].certificate.items() if k!='method'})
        checkpoint(dict(stage='SCAFFOLD_MASSES_READY',fold=f,limit=limit,method=profiles[f].certificate['method']))
    rows=[];groups={}
    for r in original:
        words=raw[r['source_index']]['line'].split(' ')[1:];d=core.tail(words,profiles[r['fold']],audit,budget);row=r|d;rows.append(row);g=groups.setdefault(r['group'],dict(lines=0,opportunities=0,observed_repeat_events=0,upper_expected=0.,fully_given_targets=0));g['lines']+=1;g['opportunities']+=d['opportunities'];g['observed_repeat_events']+=d['observed_repeat_events'];g['fully_given_targets']+=d['fully_given_targets']
        if d['upper_expected']:g['upper_expected']=nextafter(g['upper_expected']+d['upper_expected'],inf)
        checkpoint({k:row[k] for k in ('source_index','locus','group','opportunities','observed_repeat_events','upper_expected','fully_given_targets')})
    for g in groups.values():
        gap=1000*(F(g['observed_repeat_events'])-F.from_float(g['upper_expected']))/g['opportunities'];g.update(gap_bound_fraction=str(gap),gap_lower=science.float_lower(gap),observed_rate=float(F(1000*g['observed_repeat_events'],g['opportunities'])),upper_expected_rate=float(I.divide(I.positive_mul(I.point(1000),I.point(g['upper_expected'])),I.point(g['opportunities']))[1]) if g['upper_expected'] else 0.)
    for f,s in profiles.items():certs[str(f)]['conditional_normalizers']=[s.details[k] for k in sorted(s.details)]
    return dict(rows=rows,groups=groups,fits=certs,bootstrap=science.exact_bootstrap(groups,seed,audit),support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),groups=len(groups),opportunities=sum(r['opportunities'] for r in rows),repeat_events=sum(r['observed_repeat_events'] for r in rows),fully_given_targets=sum(r['fully_given_targets'] for r in rows)),given_information='first retained word, every current length/first/last scaffold; actual MSword1unused; no wordbag/future body',no_fullword_model_acceptance=True)


def evaluate(frames,container,lex,split,folds,audit,budget,checkpoint):
    views={v:view(frames[v],container['views'][v]['fits'],lex['views'][v]['fits'],split,folds,audit,1559000+i*10000,budget,lambda r:checkpoint(r|dict(view=v))) for i,v in enumerate(base.VIEWS)}
    assert [(d['support']['lines'],d['support']['tailwords'],d['support']['groups'],d['support']['opportunities'],d['support']['repeat_events']) for d in views.values()]==[(682,5000,43,4318,175),(1575,12676,45,11101,472)]
    return dict(outcome=decision(views),views=views,no_new_fit_or_profile=True,conditional_body_question_not_fullword_rescue=True,related_adaptive_TRAIN_not_pristine=True)


def qualify():
    checks=core.tiny()
    for mean,low,want in [('3','2.5','GROUP_ROBUST_SCAFFOLD_BODY_OBSTRUCTION'),('3','1','COHORT_SCAFFOLD_BODY_OBSTRUCTION'),('2','1','SCAFFOLD_BODY_OBSTRUCTION_UNRESOLVED')]:
        d=dict(bootstrap=dict(summary=dict(mean_bound_fraction=mean,low_bound_fraction=low)));assert decision(dict(a=d,b=d))==want
    # Existing source-role/fold/count reconstruction, pure invented fixtures.
    fs,fit,split,folds=science.fixture();a,b=[science.prepare(fs['ZL_EVA'],fit['views']['ZL_EVA']['fits'],split,folds,q) for q in (False,True)];assert a==b
    for mode in ('role','fold'):
        ff=copy.deepcopy(fs['ZL_EVA']);ff[0]['analysis_role']='val' if mode=='role' else 'train';ff[0]['fold']=4 if mode=='fold' else ff[0]['fold']
        try:science.prepare(ff,fit['views']['ZL_EVA']['fits'],split,folds,False)
        except AssertionError:pass
        else:raise AssertionError('scope '+mode)
    groups={g:dict(gap_lower=x) for g,x in [('a',1.),('b',-2.),('c',3.)]};aa,bb=[science.exact_bootstrap(groups,1559000,q) for q in (False,True)];assert aa==bb;science.compare(aa,json.loads(encode(aa)))
    return dict(status='PASS',source_payload_reads=0,controls=checks,role_fold_guards=True,paired_bootstrap_JSON=True,unchanged_qualified_kernel=True)


def cost():
    class Uniform:
        alphabet=sorted(base.ALPHABET);initial={c:F(1,25) for c in alphabet}
        def row(self,context):return {c:F(1,26) for c in (*self.alphabet,science.old.prior.EOS)}
    outputs=[];receipts=[]
    for audit in (False,True):
        start=time.monotonic();peak=0
        def budget():
            nonlocal peak
            assert time.monotonic()-start<45,'OWNED_DP_TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'OWNED_DP_MEMORY_CAP'
        d=core.flag_masses(Uniform(),32,audit,budget);budget();outputs.append(d);receipts.append(dict(auditor=audit,seconds=time.monotonic()-start,peak_working_set_bytes=peak))
    import numpy as np
    exact=F(1,25)*F(1,26)**32 # 31 continuations plus EOS, 30 free interior signs.
    exact*=25**30
    for d in outputs:
        assert F.from_float(float(d[0][32,0,0]))<=exact<=F.from_float(float(d[1][32,0,0]))
    delta=float(np.max(np.abs(outputs[0][1]-outputs[1][1])));assert delta<1e-10
    return dict(status='PASS',source_payload_reads=0,alphabet=25,max_length=32,receipts=receipts,maximum_upper_delta=delta)


def main(audit,owned,cost_only):
    if owned or cost_only:
        label='cost' if cost_only else 'qualification';d=Path(OUT)/label/str(time.time_ns());d.mkdir(parents=True)
        (d/'started.json').write_text(json.dumps(dict(code_sha256=base.sha('tools/E1559.py'),core_sha256=base.sha('tools/E1559_core.py'),source_payload_reads=0)))
        try:
            start=time.monotonic();r=(cost() if cost_only else qualify())|dict(seconds=time.monotonic()-start);(d/'complete.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(path=str(d),**r)));return
        except BaseException as e:(d/'original_failure.json').write_text(json.dumps(dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0)));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());assert all(base.load(reg[k])['status']=='PASS' for k in ('qualification','cost'));ph='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1559.py','tools/E1559_core.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    start=time.monotonic();peak=0;consumed=[];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph]))
    def budget():
        nonlocal peak
        assert time.monotonic()-start<300,'TIME_CAP';peak=max(peak,working_set());assert peak<768*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            containers=[]
            for path,h in SOURCES[ph].items():budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();containers.append(json.loads(archive.read_once(path,h,cap=64*1024**2)))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(dict(zip(base.VIEWS,containers[:2],strict=True)),containers[2],containers[3],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();result=json.loads(encode(result));assert len(encode(result))<=32*1024**2;maximum=None
        if audit:
            p=OUT+'/producer.json.gz';r=base.load(OUT+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={p:base.sha(p)};maximum=science.compare(result,base.readgz(p))
        p=OUT+f'/{ph}.json.gz';base.write(p,result,True);r=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',r);print(json.dumps(r))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--owned' in sys.argv,'--cost' in sys.argv)
