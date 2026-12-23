"""Actual literal TRAIN test of active depletion, replacement and page profiles."""
from collections import defaultdict
from hashlib import sha256
from math import fsum,log
from pathlib import Path
from random import Random
import gc,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1530_math as core,E1480 as old,E1500 as measurement
from tools.E1520 import base,archive,encode,compare,SOURCES
from tools.E1519_cost import working_set
OUT='results/E1533';REG='data/metadata/E1533_registration.json';PROTOCOL='experiments/E1533_ACTIVE_DEPLETION_NATIVE_PROTOCOL.md'
LAWS=('profile','replace','depletion');CONTRASTS=('depletion_replace','depletion_profile','replace_profile');PAIRS=(('depletion','replace'),('depletion','profile'),('replace','profile'));LN2=log(2)


def page_filter(component_prefixes,log_prior,audit):
    n=len(component_prefixes[0]);assert n==len(component_prefixes[1]);values=[]
    if audit:
        posterior=list(log_prior);value=0.;values=[0.]
        for j in range(1,n):
            terms=[p+xs[j]-xs[j-1] for p,xs in zip(posterior,component_prefixes,strict=True)];inc=old.prior.logsum(terms);value+=inc;values.append(value);posterior=[x-inc for x in terms]
        final=posterior
    else:
        values=[old.prior.logsum(p+xs[j] for p,xs in zip(log_prior,component_prefixes,strict=True)) for j in range(n)];normalizer=values[-1];final=[p+xs[-1]-normalizer for p,xs in zip(log_prior,component_prefixes,strict=True)]
    assert abs(values[0])<1e-10;values[0]=0.;assert abs(old.prior.logsum(final))<1e-10
    return values,final


def bootstrap(strata,audit,seed):
    sampler=base.reference_bootstrap if audit else base.bootstrap;result={}
    for i,k in enumerate(CONTRASTS):
        groups=[dict(group=g,glyphs=len(xs),gain_bits=fsum(x[i] for x in xs)) for g,xs in sorted(strata.items()) if xs];b=sampler(groups,seed);b['summary']['negative_groups']=sum(r['gain_bits']/r['glyphs'] < -1e-10 for r in groups);result[k]=b
    return result


def view(support,prepared,audit,seed,budget,checkpoint,draws=39):
    strata={s:defaultdict(list) for s in ('all','novel')};records=[];fits={};plans=[];observed=defaultdict(lambda:[0]*12);cohorts={law:[defaultdict(lambda:[0]*12) for _ in range(draws)] for law in LAWS};hashes={law:[sha256() for _ in range(draws)] for law in LAWS};page_checks=[]
    for fold,data in prepared.items():
        budget();parents=[core.Depletion(old.ProfileLaw(data['counts'],data['classes'][z],sorted(base.ALPHABET),audit),audit) for z in ('A','B')];p=float(data['probability']);lp=[log(p),log(1-p)];targets=sorted(data['targets'],key=lambda x:x[0]['source_index']);post={law:{} for law in LAWS};direct=defaultdict(lambda:{law:[0.,0.] for law in LAWS});telescope=defaultdict(lambda:{law:[] for law in LAWS})
        fit=dict(prior_exact=str(data['probability']),fitting_groups=data['groups'],count_digest=sha256(encode(data['counts'])).hexdigest(),class_digests={z:sha256(encode(c)).hexdigest() for z,c in data['classes'].items()});fits[str(fold)]=fit;checkpoint(dict(stage='FOLD_READY',fold=fold,fit=fit))
        for row,ws in targets:
            budget();component=core.all_prefixes(ws,parents);values={};flags=[w not in data['counts'] for w in ws];increments={}
            for law in LAWS:
                prior=post[law].get(row['page'],lp);values[law],post[law][row['page']]=page_filter(component[law],prior,audit);increments[law]=[b-a for a,b in zip(values[law],values[law][1:])]
                direct[row['page']][law]=[a+b[-1] for a,b in zip(direct[row['page']][law],component[law],strict=True)];telescope[row['page']][law].append(values[law][-1])
            gains=[]
            for j in range(len(ws)):
                gs=[(increments[a][j]-increments[b][j])/LN2 for a,b in PAIRS];assert abs(gs[0]+gs[2]-gs[1])<1e-10;gains.append(gs);strata['all'][row['group']].append(gs)
                if flags[j]:strata['novel'][row['group']].append(gs)
            obs=measurement.moments(ws);observed[row['group']]=[a+b for a,b in zip(observed[row['group']],obs,strict=True)];record={k:row[k] for k in ('source_index','locus','page','group','fold')};record.update(words=len(ws),tail_digest=sha256(encode(ws)).hexdigest(),novel=flags,component_prefixes=component,page_conditional_prefixes=values,gain_bits=gains,observed_moments=obs);records.append(record);checkpoint(dict(stage='LINE_SCORED',row=record))
        for page,xs in direct.items():
            errors={law:abs(old.prior.logsum(p+x for p,x in zip(lp,xs[law],strict=True))-fsum(telescope[page][law])) for law in LAWS};assert max(errors.values())<1e-8;page_checks.append(dict(fold=fold,page=page,telescope_errors=errors))
        pages=sorted({r['page'] for r,_ in targets})
        for d in range(draws):
            budget();rng=Random(seed+1000*fold+d);pageclasses={page:0 if rng.random()<p else 1 for page in pages};plan=[]
            for row,ws in targets:
                budget();z=pageclasses[row['page']];parent=parents[z];firstseed,parentseed=rng.getrandbits(64),rng.getrandbits(64);seeds=[rng.getrandbits(64) for _ in range(len(ws)-1)];first=parent.component.draw(Random(firstseed));u=core.draw_H(first,parent,Random(parentseed),audit);plan.append([row['source_index'],z,firstseed,parentseed,seeds])
                for law in LAWS:
                    output=core.draw_future(first,u,parent,seeds,law,audit);assert output[0]==first and len(output)==len(ws);cs=measurement.moments(output);cohorts[law][d][row['group']]=[a+b for a,b in zip(cohorts[law][d][row['group']],cs,strict=True)];hashes[law][d].update(encode([row['source_index'],output]))
                parent.reset_outgoing()
            plans.append(dict(fold=fold,draw=d,seed=seed+1000*fold+d,page_classes=pageclasses,lines=plan));checkpoint(dict(stage='COHORT_FOLD_COMPLETE',fold=fold,draw=d,hashes={law:hashes[law][d].hexdigest() for law in LAWS},groups={law:dict(cohorts[law][d]) for law in LAWS}))
        checkpoint(dict(stage='FOLD_COMPLETE',fold=fold,root_cache_sizes=[len(x.words) for x in parents],direct_remaining_calls=sum(x.direct_remaining_calls for x in parents),outside_roundoff=max(x.outside_roundoff for x in parents)));del parents;gc.collect()
    assert len(records)==support['lines'] and sum(r['words'] for r in records)==support['words'] and sum(sum(r['novel']) for r in records)==support['novel_words'];actual=measurement.rates(observed);predictions={}
    for law,ds in cohorts.items():
        assert all(d.keys()==observed.keys() and all(d[g][2]==observed[g][2] and d[g][4]==observed[g][4] and sum(d[g][5:9])==sum(observed[g][5:9]) for g in d) for d in ds);rates=[measurement.rates(d) for d in ds];mean=[fsum(r[j] for r in rates)/draws for j in range(5)];low=[min(r[j] for r in rates) for j in range(5)];high=[max(r[j] for r in rates) for j in range(5)];passes=all(low[j]<=actual[j]<=high[j] and abs(mean[j]-actual[j])<=tol for j,tol in enumerate((2,2,10)));predictions[law]=dict(mean=mean,minimum=low,maximum=high,rates=rates,recurrence_calibrated=passes,groups=[dict(d) for d in ds],cohort_hashes=[h.hexdigest() for h in hashes[law]])
    bs={s:bootstrap(gs,audit,seed+(s=='novel')) for s,gs in strata.items()};return dict(support=support,rows=records,fits=fits,seed_plans=plans,page_telescope_checks=page_checks,observed_rates=actual,observed_group_counts=dict(observed),predictions=predictions,bootstrap=bs,summaries={s:{k:x['summary'] for k,x in b.items()} for s,b in bs.items()},novel_unscored_groups=sorted(set(observed)-set(strata['novel'])))


def decision(views):
    def win(k,sign=1):return all(sign*d['summaries'][s][k]['mean']>.01 and sign*d['summaries'][s][k]['low' if sign==1 else 'high']>0 for d in views.values() for s in ('all','novel'))
    winner='depletion' if win('depletion_replace') and win('depletion_profile') else 'replace' if win('depletion_replace',-1) and win('replace_profile') else 'profile' if win('depletion_profile',-1) and win('replace_profile',-1) else None
    return dict(winner=winner,outcome=winner.upper()+('_RECURRENCE_COMPONENT_SUPPORTED' if all(d['predictions'][winner]['recurrence_calibrated'] for d in views.values()) else '_PREDICTIVE_ONLY') if winner else 'UNRESOLVED')


def evaluate(read,audit,budget,checkpoint):
    meta=read(old.META);split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        frame=read(f'results/E1165/v1/{v}/frame.json.gz');base.validate_frame(frame,split,folds,base.ALPHABET);keys=('source_index','locus','page','group','fold');assert sorted([{k:r[k] for k in keys} for r in meta['joins'] if r['view']==v],key=lambda r:r['source_index'])==sorted([{k:r[k] for k in keys} for r in frame],key=lambda r:r['source_index']);ready[v]=old.prepare(frame,old.labels(meta,v,split,folds),audit)
    assert [(d[0]['lines'],d[0]['words']) for d in ready.values()]==[(682,5000),(1575,12676)]
    if not all(d[0]['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',views={v:dict(support=d[0]) for v,d in ready.items()})
    views={v:view(*d,audit,1533000+10000000*i,budget,lambda r:checkpoint(r|dict(view=v))) for i,(v,d) in enumerate(ready.items())};return dict(views=views,**decision(views))


def selfcheck():
    # New orchestration only; E1530 mathematical/cost workers remain closed.
    chunks=[[[0.,log(.2),log(.02)],[0.,log(.4),log(.12)]],[[0.,log(.5),log(.2)],[0.,log(.1),log(.02)]]];lp=[log(.3),log(.7)];out=[]
    for audit in (False,True):
        prior=list(lp);total=0.
        for xs in chunks:values,prior=page_filter(xs,prior,audit);total+=values[-1]
        direct=old.prior.logsum(p+fsum(c[z][-1] for c in chunks) for z,p in enumerate(lp));assert abs(total-direct)<1e-12;out.append(total)
        prior=list(lp);reverse=0.
        for xs in reversed(chunks):values,prior=page_filter(xs,prior,audit);reverse+=values[-1]
        assert abs(reverse-total)<1e-12
    assert abs(out[0]-out[1])<1e-12
    ss={str(i):[[i/10.,.1,.1-i/10.],[-.1,.2,.3]] for i in range(8)};a=bootstrap(ss,False,1533000);b=bootstrap(ss,True,1533000);compare(a,b);compare(a,json.loads(encode(a)))
    for winner in LAWS:
        vals={'depletion_replace':1 if winner=='depletion' else -1,'depletion_profile':1 if winner=='depletion' else -1,'replace_profile':1 if winner=='replace' else -1};d=dict(summaries={s:{k:dict(mean=x,low=x,high=x) for k,x in vals.items()} for s in ('all','novel')},predictions={law:dict(recurrence_calibrated=True) for law in LAWS});assert decision({'a':d,'b':d})['winner']==winner
    row=dict(group='owned',page='owned',fold=0,source_index=0,locus='owned.1',line='aa aa ab',K=3,glyphs=6);split={'owned':dict(split='train',pages=['owned'])};folds={'owned':0};base.validate_frame([row],split,folds,('a','b'))
    for bad,sp in [(row|dict(analysis_role='validation'),split),(row,{'owned':dict(split='validation',pages=['owned'])})]:
        try:base.validate_frame([bad],sp,folds,('a','b'))
        except AssertionError:pass
        else:raise AssertionError('protected role admitted')
    return dict(page_filter_direct_prequential_identity=True,page_joint_telescope=True,whole_line_order_invariance=True,group_bootstrap_and_JSON_replay=True,winner_logic=True,role_barriers=True,inherited_E1530_workers_not_rerun=True)


def main(audit,qualify):
    if qualify:
        start=time.monotonic();checks=selfcheck();base.write(OUT+'/owned_orchestration_qualification.json',checks|dict(source_reads=0,seconds=time.monotonic()-start));print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());assert reg['native_limits']==dict(seconds=1800,memory_bytes=1024**3)
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1533.py','tools/E1530_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES,planning_exception=reg['planning_exception']));start=time.monotonic();consumed=[];peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<1800,'TIME_CAP';size=working_set();peak=max(peak,size);assert size<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in SOURCES and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=SOURCES[path]))+'\n');journal.flush()
                if path.endswith('.gz'):raw=archive.read_once(path,SOURCES[path],cap=8*1024**2)
                else:raw=(ROOT/path).read_bytes();assert len(raw)<8*1024**2 and sha256(raw).hexdigest()==SOURCES[path]
                return json.loads(raw)
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<32*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(SOURCES);budget();result=json.loads(encode(result));maximum=None
        if audit:
            path=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={path:base.sha(path)};maximum=compare(result,base.readgz(path))
        assert len(encode(result))<64*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],winner=result.get('winner'),freeze_commit=freeze,sources_consumed=consumed,outputs={output:base.sha(output)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--qualify' in sys.argv)
