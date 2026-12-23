"""Arbitrary exact reuse versus unfamiliar one-substitution introductions."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import inf,nextafter
from pathlib import Path
import copy,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1554_core as core,E1549 as prior,E1551 as fixture_source
from tools.E1519_cost import working_set
science=prior.science;base,archive,encode=science.base,science.archive,science.encode
SOURCES=prior.SOURCES;OUT='results/E1554';REG='data/metadata/E1554_registration.json';PROTOCOL='experiments/E1554_UNFAMILIAR_NEARFORM_INTRODUCTION_PROTOCOL.md'

def view(frame,fits,lexfits,split,folds,audit,seed,budget,checkpoint):
    original,prepared=science.prepare(frame,fits,split,folds,audit);profiles={};engines={};certificates={}
    for f,d in prepared.items():
        budget();cert=prior.previous.check_lexical_fit(d['fit'],lexfits[str(f)]);models={z:science.old.ProfileLaw(d['counts'],d['classes'][z],sorted(base.ALPHABET),audit) for z in ('A','B')};profiles[f]=core.six.Profiles(models,d['prior'],d['classes'],cert['unseen_gate'],audit,budget);engines[f]=core.Engine(profiles[f],d['counts'],audit,budget);certificates[str(f)]=dict(original_fit_identity={k:d['fit'][k] for k in ('prior_exact','fitting_groups','count_digest','class_digests')},fitting_vocabulary_size=len(d['counts']),fitting_vocabulary_digest=sha256(encode(sorted(d['counts']))).hexdigest(),frozen_lexical_certificate=cert,six_profile_certificate=profiles[f].certificate);checkpoint(dict(stage='FRESH_LAWS_READY',fold=f,record=certificates[str(f)]))
    histories=defaultdict(set);pagegroups={};groups={};rows=[]
    for raw in sorted(frame,key=lambda r:r['source_index']):
        budget();page=raw['page'];assert pagegroups.setdefault(page,raw['group'])==raw['group'];words=raw['line'].split(' ')[1:];d=core.tail(words,engines[raw['fold']],histories[page],budget,encode);row={k:raw[k] for k in ('source_index','page','locus','group','fold')};row.update(words=len(words),tail_digest=sha256(encode(words)).hexdigest(),**d);rows.append(row);g=groups.setdefault(raw['group'],dict(lines=0,opportunities=0,observed_innovation_events=0,upper_expected=0.,component_upper_sums={z:0. for z in core.LABELS}));g['lines']+=1;g['opportunities']+=d['opportunities'];g['observed_innovation_events']+=d['observed_innovation_events']
        if d['upper_expected']:g['upper_expected']=nextafter(g['upper_expected']+d['upper_expected'],inf)
        for target in d['targets']:
            for z,value in target['component_upper'].items():
                if value:g['component_upper_sums'][z]=nextafter(g['component_upper_sums'][z]+value,inf)
        checkpoint({k:row[k] for k in ('source_index','locus','page','group','opportunities','observed_innovation_events','upper_expected','page_history_before_given_digest','page_history_after_digest')})
    for g in groups.values():
        gap=1000*(F(g['observed_innovation_events'])-F.from_float(g['upper_expected']))/g['opportunities'];g.update(gap_bound_fraction=str(gap),gap_lower=science.float_lower(gap),observed_rate=float(F(1000*g['observed_innovation_events'],g['opportunities'])),upper_expected_rate=float(core.I.divide(core.I.positive_mul(core.I.point(1000.),core.I.point(g['upper_expected'])),core.I.point(g['opportunities']))[1]))
    return dict(rows=rows,groups=groups,fits=certificates,neighbor_work={str(f):dict(parents=len(e.cache),outside_fit_candidates=e.candidates) for f,e in engines.items()},bootstrap=science.exact_bootstrap(groups,seed,audit),support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),opportunities=sum(r['opportunities'] for r in rows),groups=len(groups)))

def decision(views):
    means=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in views.values());robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in views.values());return ('GROUP_ROBUST_EXACT_REUSE_INNOVATION_OBSTRUCTION' if robust else 'COHORT_INNOVATION_OBSTRUCTION') if means else 'INNOVATION_ENVELOPE_UNRESOLVED'

def evaluate(frames,metadata,lexical,split,folds,audit,budget,checkpoint,owned=False):
    views={v:view(frames[v],metadata['views'][v]['fits'],lexical['views'][v]['fits'],split,folds,audit,1554000+i*10000,budget,lambda r:checkpoint(r|dict(view=v))) for i,v in enumerate(base.VIEWS)}
    if not owned:assert [(d['support']['lines'],d['support']['tailwords'],d['support']['opportunities'],d['support']['groups']) for d in views.values()]==[(682,5000,4318,43),(1575,12676,11101,45)]
    return dict(outcome=decision(views),views=views,arbitrary_exact_copy_event_probability=0,conditioned_on_first_retained_and_current_q_only=True,no_new_fit_or_strength=True,not_a_calibrated_rejection_probability=True)

def small():
    common=Counter({'aqy':4,'abn':3,'qay':5,'qy':1,'ay':2,'by':4});classes={'A':Counter({'aqy':3,'qay':2,'abn':1}),'B':Counter({'by':3,'ay':1,'qy':1})};models={z:science.old.ProfileLaw(common,c,tuple('abnqy'),False) for z,c in classes.items()};return common,classes,models

def unit_checks():
    common,classes,models=small();profiles=core.six.Profiles(models,F(2,5),classes,.5,False,lambda:None);engines=[core.Engine(profiles,common,a,lambda:None) for a in (False,True)];checks=0
    for parent in ('q','y','aqy','qqy','aqq'):
        recs=[e.neighbors(parent) for e in engines];assert recs[0]['words']==recs[1]['words'] and all(w not in common and core.one_substitution(parent,w) for w in recs[0]['words']);assert len(recs[0]['words'])==len(set(recs[0]['words']))
        for i,w in enumerate(recs[0]['words']):
            for z in ('A','B'):
                truth=core.probability.word_probability(models[z],w,False)
                for rec in recs:
                    lo,hi=rec['masses'][z];assert F.from_float(float(lo[i]))<=truth<=F.from_float(float(hi[i]));checks+=1
    outputs=[]
    for engine in engines:
        history=set();a=core.tail(['aqy','any','any','qny','by'],engine,history,lambda:None,encode);assert a['observed_innovation_events']==2 and a['opportunities']==4;b=core.tail(['aqy','any','qny'],engine,history,lambda:None,encode);assert b['observed_innovation_events']==0;outputs.append((a,b));pool=core.Pool(engine,set());pool.observe('aqy');pool.observe('aqq');expected={p[:j]+c+p[j+1:] for p in ('aqy','aqq') for j in range(len(p)) for c in engine.alphabet if c!=p[j]}-set(common)-pool.past;assert set(pool.active)==expected
        # Exact denominator/mass reference, independent of interval arithmetic.
        exactden={};pi=profiles.four.prior;g0=profiles.four.g0;V=sorted(set(classes['A'])|set(classes['B']))
        for z in ('A','B'):
            exactden['G_'+z]=[1-models[z].initial['q'],models[z].initial['q']];C=classes[z].total();nq=sum(n for w,n in classes[z].items() if w.startswith('q'));q=(models[z].initial['q']+F(nq,C))/2;exactden['C_'+z]=[1-q,q]
        for h in (0,1):
            Qq=pi*exactden['G_A'][h]+(1-pi)*exactden['G_B'][h];known=[w for w in V if w.startswith('q')==bool(h)];records=[profiles.four.exact_masses(w) for w in known];remaining=Qq-sum((pi*a+(1-pi)*b for a,b,ja,jb in records),F());exactden.setdefault('L_A',[]).append(sum((ja for a,b,ja,jb in records),F())+g0*remaining);exactden.setdefault('L_B',[]).append(sum((jb for a,b,ja,jb in records),F())+(1-g0)*remaining)
        for h in (0,1):
            caps=pool.caps(h);true=[]
            for label in core.LABELS:
                mass=F()
                for w in expected:
                    if w.startswith('q')!=bool(h):continue
                    aa,bb,ja,jb=profiles.four.exact_masses(w);mass+=dict(G_A=aa,G_B=bb,L_A=ja,L_B=jb,C_A=aa/2,C_B=bb/2)[label]
                p=mass/exactden[label][h];assert F.from_float(caps[label])>=p and float(F.from_float(caps[label])-p)<1e-8;true.append(p);checks+=1
            for copy_rate in (F(),F(1,3),F(1)):
                assert (1-copy_rate)*sum(true,F())/len(true)<=max(true);checks+=1
    science.compare(*[dict(a=o[0],b=o[1]) for o in outputs]);a=core.tail(['aqy','any'],engines[0],set(),lambda:None,encode);b=core.tail(['aqy','abn'],engines[0],set(),lambda:None,encode);assert a['targets'][0]['component_upper']==b['targets'][0]['component_upper'];assert b['observed_innovation_events']==0;assert core.tail(['abq','abn'],engines[0],set(),lambda:None,encode)['observed_innovation_events']==0
    for means,lows,label in (([3,3],[2.5,2.5],'GROUP_ROBUST_EXACT_REUSE_INNOVATION_OBSTRUCTION'),([3,3],[1,3],'COHORT_INNOVATION_OBSTRUCTION'),([1,3],[0,2.5],'INNOVATION_ENVELOPE_UNRESOLVED')):
        vv={str(i):dict(bootstrap=dict(summary=dict(mean_bound_fraction=str(m),low_bound_fraction=str(l)))) for i,(m,l) in enumerate(zip(means,lows,strict=True))};assert decision(vv)==label
    science.compare(dict(a=a),json.loads(encode(dict(a=a))));frames,metadata,split,folds=fixture_source.fixture();wrong=copy.deepcopy(frames['ZL_EVA']);wrong[0]['analysis_role']='val'
    try:science.prepare(wrong,metadata['views']['ZL_EVA']['fits'],split,folds,False)
    except AssertionError:pass
    else:raise AssertionError('protected role')
    return dict(status='PASS',exact_enclosure_and_copy_mixture_checks=checks,source_payload_reads=0,overlapping_unique_union=True,known_and_pastpage_excluded=True,firstword_currentq_no_targetbody=True,all_decision_levels=True,source_role_refused=True,JSON_roundtrip=True)

def cost():
    frames,metadata,split,folds=fixture_source.fixture();lexical=dict(views={})
    for v,d in metadata['views'].items():
        fs=copy.deepcopy(d['fits'])
        for f,r in fs.items():p=float(F(r['prior_exact']));r['lexical']=dict(unseen_gate=.5,bias=0.,prior=p,gate_mean=p,normalizers=[1.,1.])
        lexical['views'][v]=dict(fits=fs)
    outputs=[];receipts=[]
    for audit in (False,True):
        phase='auditor' if audit else 'producer';start=time.monotonic();peak=0
        def budget():
            nonlocal peak
            assert time.monotonic()-start<300,'OWNED_TIME_CAP';peak=max(peak,working_set());assert peak<768*1024**2,'OWNED_MEMORY_CAP'
        result=evaluate(frames,metadata,lexical,split,folds,audit,budget,lambda r:None,owned=True);result=json.loads(encode(result));size=len(encode(result));assert size<32*1024**2;budget();receipt=dict(auditor=audit,seconds=time.monotonic()-start,peak_working_set_bytes=peak,result_bytes=size);base.write(OUT+'/owned_cost/'+phase+'.json.gz',result,True);base.write(OUT+'/owned_cost/'+phase+'_complete.json',receipt);outputs.append(result);receipts.append(receipt)
    maximum=science.compare(*outputs);return dict(status='PASS',source_payload_reads=0,fullsize_receipts=receipts,maximum_audit_delta=maximum,full_2257_invented_row_geometry=True,fabricated_lexical_certificates_owned_only=True)

def main():
    if '--unit' in sys.argv:
        tag=str(time.time_ns());path=OUT+'/unit/'+tag
        try:r=unit_checks();r['code_sha256']=base.sha('tools/E1554.py');r['core_sha256']=base.sha('tools/E1554_core.py');base.write(path+'_pass.json',r);print(json.dumps(r|dict(receipt=path+'_pass.json')));return
        except BaseException as e:base.write(path+'_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    if '--owned-cost' in sys.argv:
        assert not (ROOT/OUT/'owned_cost/started.json').exists();base.write(OUT+'/owned_cost/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1554.py'),core_sha256=base.sha('tools/E1554_core.py')))
        try:r=cost();base.write(OUT+'/owned_cost/complete.json',r);print(json.dumps(r));return
        except BaseException as e:base.write(OUT+'/owned_cost/original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0,no_cost_rerun=True));raise
    audit='--audit' in sys.argv;reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1554.py','tools/E1554_core.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    phase='auditor' if audit else 'producer';start=time.monotonic();peak=0;consumed=[];base.write(OUT+f'/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES[phase]))
    def budget():
        nonlocal peak
        assert time.monotonic()-start<600,'TIME_CAP';peak=max(peak,working_set());assert peak<1024**3,'MEMORY_CAP'
    try:
        data=[]
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            for path,h in SOURCES[phase].items():
                budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();d=json.loads(archive.read_once(path,h,cap=64*1024**2));data.append(dict(views={v:dict(fits=d['views'][v]['fits']) for v in base.VIEWS}) if not path.endswith('frame.json.gz') else d)
            def checkpoint(d):progress.write(encode(d).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(dict(zip(base.VIEWS,data[:2],strict=True)),data[2],data[3],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();result=json.loads(encode(result));assert len(encode(result))<32*1024**2;maximum=None
        if audit:
            p=OUT+'/producer.json.gz';pr=base.load(OUT+'/producer_complete.json');assert pr['freeze_commit']==freeze and pr['outputs']=={p:base.sha(p)};maximum=science.compare(result,base.readgz(p))
        p=OUT+f'/{phase}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise

if __name__=='__main__':main()
