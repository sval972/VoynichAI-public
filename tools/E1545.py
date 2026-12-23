"""Sequential complete-word repeat envelope with current q bit supplied."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import inf,nextafter,prod
from pathlib import Path
import json,subprocess,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1539 as science
from tools.E1519_cost import working_set
base,archive,encode,I=science.base,science.archive,science.encode,science.I
SOURCES=science.SOURCES;OUT='results/E1545';REG='data/metadata/E1545_registration.json';PROTOCOL='experiments/E1545_SEEN_WORD_ENVELOPE_PROTOCOL.md'


def word_probability(b,w,audit):
    assert w and all(c in b.alphabet for c in w);START,EOS=science.old.prior.START,science.old.prior.EOS
    if audit:
        contexts=[(START,w[0])]+[tuple(w[j-2:j]) for j in range(2,len(w)+1)]
        factors=[b.initial[w[0]]]+[b.row(c)[w[j] if j<len(w) else EOS] for j,c in enumerate(contexts,1)];p=prod(reversed(factors))
    else:
        p=b.initial[w[0]];context=(START,w[0])
        for c in w[1:]:p*=b.row(context)[c];context=(context[-1],c)
        p*=b.row(context)[EOS]
    assert isinstance(p,F) and 0<p<=1;return p


def tail_bounds(words,models,audit,caches,budget):
    assert words;seen={words[0]};masses={z:[I.point(0.),I.point(0.)] for z in models};denominators={z:[I.exact(1-b.initial['q']),I.exact(b.initial['q'])] for z,b in models.items()}
    def probability(z,w):
        if w not in caches[z]:caches[z][w]=I.pack(I.exact(word_probability(models[z],w,audit)))
        return tuple(np.asarray(x) for x in caches[z][w])
    for z in models:masses[z][int(words[0].startswith('q'))]=probability(z,words[0])
    records=[];total=0.;observed=0
    for t in range(1,len(words)):
        budget();h=int(words[t].startswith('q'));parts={}
        # Only the current q bit is supplied before the target's repeat event.
        for z in models:
            if audit:
                members=sorted(w for w in seen if int(w.startswith('q'))==h)
                mass=I.positive_sum(tuple(np.array([probability(z,w)[k] for w in members]) for k in (0,1)),0,True) if members else I.point(0.)
            else:mass=masses[z][h]
            parts[z]=min(1.,float(I.divide(mass,denominators[z][h])[1])) if mass[1]>0 else 0.
        upper=max(parts.values());event=int(words[t] in seen);observed+=event
        if upper:total=nextafter(total+upper,inf)
        records.append(dict(position=t,current_q_given=h,seen_unique=len(seen),seen_digest=sha256(encode(sorted(seen))).hexdigest(),component_repeat_upper=parts,repeat_probability_upper=upper,event=event))
        if not event:
            seen.add(words[t])
            if not audit:
                for z in models:masses[z][h]=I.positive_add(masses[z][h],probability(z,words[t]))
    return dict(targets=records,opportunities=len(words)-1,observed_repeat_events=observed,upper_expected_repeat_events=total)


def view(frame,fits,split,folds,audit,seed,budget,checkpoint):
    original,prepared=science.prepare(frame,fits,split,folds,audit);raw={r['source_index']:r for r in frame};groups={};rows=[];models={};caches={};fitrecords={}
    for f,d in prepared.items():
        models[f]={z:science.old.ProfileLaw(d['counts'],d['classes'][z],sorted(base.ALPHABET),audit) for z in ('A','B')};caches[f]={z:{} for z in models[f]};fitrecords[str(f)]=dict(fit=d['fit'],original_prior_unused=str(d['prior']),policy='Arbitrary history-dependent A/B weights; currentq given, fixed B_z(w|q)')
    for r in original:
        budget();f=r['fold'];ws=raw[r['source_index']]['line'].split(' ')[1:];result=tail_bounds(ws,models[f],audit,caches[f],budget);g=groups.setdefault(r['group'],dict(lines=0,opportunities=0,observed_repeat_events=0,upper_expected_repeat_events=0.));g['lines']+=1;g['opportunities']+=result['opportunities'];g['observed_repeat_events']+=result['observed_repeat_events'];up=result['upper_expected_repeat_events']
        if up:g['upper_expected_repeat_events']=nextafter(g['upper_expected_repeat_events']+up,inf)
        out=r|result;rows.append(out);checkpoint(dict(source_index=r['source_index'],group=r['group'],opportunities=result['opportunities'],observed_repeat_events=result['observed_repeat_events'],upper_expected_repeat_events=up))
    for g in groups.values():
        gap=1000*(F(g['observed_repeat_events'])-F.from_float(g['upper_expected_repeat_events']))/g['opportunities'];g['gap_lower']=science.float_lower(gap);g['gap_bound_fraction']=str(gap);g['observed_rate']=float(F(1000*g['observed_repeat_events'],g['opportunities']));g['upper_expected_rate']=float(I.divide(I.positive_mul(I.point(1000),I.point(g['upper_expected_repeat_events'])),I.point(g['opportunities']))[1]) if g['upper_expected_repeat_events'] else 0.
    # Cache membership differs by arithmetic route: auditor evaluates seen words
    # only when their q bit recurs. Output only the intersection-independent fit
    # certificates and row probabilities, not incidental work-cache membership.
    return dict(rows=rows,groups=groups,fits=fitrecords,bootstrap=science.exact_bootstrap(groups,seed,audit),support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),groups=len(groups),opportunities=sum(r['opportunities'] for r in rows)),claim='First retained word/currentq given; arbitrary class/q policies; complete spelling beyondq predicted; no stationary start or priorweights',work_cache_stored=False)


def evaluate(frames,container,split,folds,audit,budget,checkpoint,expected=None):
    views={v:view(frames[v],container['views'][v]['fits'],split,folds,audit,1545000+i*10000,budget,lambda r:checkpoint(r|dict(view=v))) for i,v in enumerate(base.VIEWS)}
    shape=[(d['support']['lines'],d['support']['tailwords'],d['support']['groups']) for d in views.values()];assert shape==(expected if expected is not None else [(682,5000,43),(1575,12676,45)])
    means=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in views.values());robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in views.values());outcome=('GROUP_SENSITIVITY_ROBUST_SEQUENTIAL_OBSTRUCTION' if robust else 'COHORT_SEQUENTIAL_REPEAT_OBSTRUCTION') if means else 'SEQUENTIAL_BOUND_UNRESOLVED';return dict(outcome=outcome,views=views,currentq_given=True,initial_word_given=True,no_policy_fit=True)


def qualify():
    vocab=('aa','ay','qa','qy');Bs=[dict(zip(vocab,[F(x,10) for x in raw],strict=True)) for raw in ([4,1,1,4],[1,4,4,1])];checks=0
    for n in range(1,4):
        for prefix in product(vocab,repeat=n):
            for h in (0,1):
                components=[sum((B[w] for w in set(prefix) if w.startswith('q')==bool(h)),F())/sum(B[w] for w in vocab if w.startswith('q')==bool(h)) for B in Bs];cap=max(components)
                for weight in (F(),F(1,5),F(1,2),F(1)):
                    assert weight*components[0]+(1-weight)*components[1]<=cap;checks+=1
    assert max(B['aa']/(B['aa']+B['ay']) for B in Bs)==F(4,5)<1
    frames,container,split,folds=science.fixture();expected=[(len(rs),sum(r['K']-1 for r in rs),len({r['group'] for r in rs})) for rs in frames.values()];outputs=[];receipts=[]
    for audit in (False,True):
        start=time.monotonic();peak=0
        def budget():
            nonlocal peak
            assert time.monotonic()-start<90,'OWNED_TIME_CAP';peak=max(peak,working_set());assert peak<256*1024**2,'OWNED_MEMORY_CAP'
        result=evaluate(frames,container,split,folds,audit,budget,lambda r:None,expected=expected);assert all(d['support']['opportunities']==d['support']['tailwords']-d['support']['lines'] for d in result['views'].values());size=len(encode(result));assert size<=32*1024**2;outputs.append(result);receipts.append(dict(auditor=audit,seconds=time.monotonic()-start,result_bytes=size,peak_working_set_bytes=peak))
    maximum=science.compare(*outputs);science.compare(outputs[0],json.loads(encode(outputs[0])))
    toy=science.old.ProfileLaw(Counter(aa=10,ay=10,qa=10),Counter(aa=8,ay=4,qa=1),sorted(base.ALPHABET),False)
    for w in ('a','aa','qa','aay','qaaaaay'):assert word_probability(toy,w,False)==word_probability(toy,w,True)
    a=tail_bounds(['aa','ay'],{'A':toy},False,{'A':{}},lambda:None);b=tail_bounds(['aa','aa'],{'A':toy},False,{'A':{}},lambda:None);assert a['targets'][0]['repeat_probability_upper']==b['targets'][0]['repeat_probability_upper'] and a['observed_repeat_events']==0 and b['observed_repeat_events']==1
    repeated=tail_bounds(['aa','aa','aa'],{'A':toy},False,{'A':{}},lambda:None);assert repeated['observed_repeat_events']==2 and repeated['targets'][0]['component_repeat_upper']==repeated['targets'][1]['component_repeat_upper']
    bad=[dict(frames['ZL_EVA'][0],analysis_role='val')]
    try:science.prepare(bad,container['views']['ZL_EVA']['fits'],split,folds,False)
    except AssertionError:pass
    else:raise AssertionError('protected role')
    return dict(status='PASS',source_payload_reads=0,finite_prefix_mixture_checks=checks,memory_can_exceed_envelope=True,fullsize_receipts=receipts,maximum_audit_delta=maximum,target_body_excluded_from_bound=True,deduplicated_seen_set_and_one_event_per_target=True,exact_word_factor_products=True,protected_role_refused=True,full_JSON_group_bootstrap=True)


def main(audit,owned):
    if owned:
        base.write(OUT+'/owned_started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1545.py')))
        try:r=qualify();base.write(OUT+'/owned_qualification.json',r);print(json.dumps(r));return
        except BaseException as e:base.write(OUT+'/owned_original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0,no_rerun=True));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());ph='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1545.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    start=time.monotonic();peak=0;consumed=[];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph]))
    def budget():
        nonlocal peak
        assert time.monotonic()-start<120,'TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            containers=[]
            for path,h in SOURCES[ph].items():budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();containers.append(json.loads(archive.read_once(path,h,cap=64*1024**2)))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(dict(zip(base.VIEWS,containers[:2],strict=True)),containers[2],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
            assert [d['support']['opportunities'] for d in result['views'].values()]==[4318,11101]
        budget();result=json.loads(encode(result));assert len(encode(result))<=32*1024**2;maximum=None
        if audit:
            p=OUT+'/producer.json.gz';r=base.load(OUT+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={p:base.sha(p)};maximum=science.compare(result,base.readgz(p))
        p=OUT+f'/{ph}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--owned' in sys.argv)
