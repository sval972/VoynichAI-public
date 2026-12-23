"""Frozen six-profile repeat bound on both original uncertain-gap readings."""
from fractions import Fraction as F
from hashlib import sha256
from math import inf,nextafter
from pathlib import Path
import copy,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1549 as fixed,E1254 as paired
from tools.E1519_cost import working_set
science,core=fixed.science,fixed.core
base,archive,encode,I=science.base,science.archive,science.encode,science.I
OUT='results/E1558';REG='data/metadata/E1558_registration.json';PROTOCOL='experiments/E1558_UNCERTAIN_GAP_REPEAT_PROTOCOL.md'
UNCERTAIN=paired.source.SOURCE;STRICT='results/E1165/v1/ZL_EVA/frame.json.gz'
LEXICAL=fixed.previous.LEXICAL
SOURCES={ph:{UNCERTAIN:paired.source.HASH,STRICT:science.FRAMES[STRICT],f'results/E1533/{ph}.json.gz':science.SOURCES[ph][f'results/E1533/{ph}.json.gz'],LEXICAL:fixed.previous.LEXICAL_SHA} for ph in ('producer','auditor')}


def decision(policies):
    both=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in policies.values())
    robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in policies.values())
    return ('BOTH_POLICY_GROUP_ROBUST_REPEAT_OBSTRUCTION' if robust else 'BOTH_POLICY_COHORT_REPEAT_OBSTRUCTION') if both else 'UNCERTAIN_GAP_REPEAT_EXTENSION_UNRESOLVED'


def score(rows,profiles,audit,budget,checkpoint):
    groups={};out=[]
    for r in rows:
        budget();allwords=r['line'].split(' ');words=allwords[1:]
        assert len(allwords)==r['K'] and len(words)>=2 and all(set(w)<=set(base.ALPHABET) for w in words)
        d=core.tail(words,profiles[r['fold']],audit,budget)
        identity={k:r[k] for k in ('source_index','locus','page','group','fold','policy','K')}
        row=identity|d|dict(words=len(words),tail_digest=sha256(encode(words)).hexdigest(),unspaced_full_digest=sha256(''.join(allwords).encode()).hexdigest(),omitted_first_digest=sha256(allwords[0].encode()).hexdigest())
        out.append(row);g=groups.setdefault(r['group'],dict(lines=0,opportunities=0,observed_repeat_events=0,upper_expected=0.))
        g['lines']+=1;g['opportunities']+=d['opportunities'];g['observed_repeat_events']+=d['observed_repeat_events']
        if d['upper_expected']['six']:g['upper_expected']=nextafter(g['upper_expected']+d['upper_expected']['six'],inf)
        checkpoint(identity|dict(opportunities=d['opportunities'],observed_repeat_events=d['observed_repeat_events'],six_upper=d['upper_expected']['six']))
    for g in groups.values():
        gap=1000*(F(g['observed_repeat_events'])-F.from_float(g['upper_expected']))/g['opportunities']
        g.update(gap_lower=science.float_lower(gap),gap_bound_fraction=str(gap),observed_rate=float(F(1000*g['observed_repeat_events'],g['opportunities'])),upper_expected_rate=float(I.divide(I.positive_mul(I.point(1000),I.point(g['upper_expected'])),I.point(g['opportunities']))[1]) if g['upper_expected'] else 0.)
    return dict(rows=out,groups=groups,bootstrap=science.exact_bootstrap(groups,1558000,audit),support=dict(lines=len(rows),groups=len(groups),tailwords=sum(r['words'] for r in out),opportunities=sum(r['opportunities'] for r in out)))


def evaluate(containers,scope,split,folds,audit,budget,checkpoint):
    frame=paired.layout.project(containers[UNCERTAIN],scope,split,audit)
    assert frame['readiness']['ready'] and len(frame['excluded'])==686
    fits=containers[f'results/E1533/{"auditor" if audit else "producer"}.json.gz']['views']['ZL_EVA']['fits']
    lex=containers[LEXICAL]['views']['ZL_EVA']['fits']
    _,prepared=science.prepare(containers[STRICT],fits,split,folds,audit);profiles={};certs={}
    for f,d in prepared.items():
        budget();cert=fixed.previous.check_lexical_fit(d['fit'],lex[str(f)])
        models={z:science.old.ProfileLaw(d['counts'],d['classes'][z],sorted(base.ALPHABET),audit) for z in ('A','B')}
        profiles[f]=core.Profiles(models,d['prior'],d['classes'],cert['unseen_gate'],audit,budget)
        certs[str(f)]=dict(original_fit_identity={k:d['fit'][k] for k in ('prior_exact','fitting_groups','count_digest','class_digests')},frozen_lexical_certificate=cert,six_profile_certificate=profiles[f].certificate)
        checkpoint(dict(stage='PROFILE_READY',fold=f))
    policies={}
    for p,rows in frame['rows'].items():
        for r in rows:
            f=r['fold'];assert folds[r['group']]==f and all(r['group'] not in gs for gs in prepared[f]['fit']['fitting_groups'].values())
        policies[p]=score(rows,profiles,audit,budget,checkpoint)
        assert policies[p]['support']['lines']==525 and policies[p]['support']['groups']==41
    a,b=policies.values();assert a['bootstrap']['groups']==b['bootstrap']['groups'] and a['bootstrap']['indices']==b['bootstrap']['indices']
    for x,y in zip(a['rows'],b['rows'],strict=True):
        assert all(x[k]==y[k] for k in ('locus','page','group','fold','unspaced_full_digest'))
    return dict(outcome=decision(policies),policies=policies,excluded=frame['excluded'],readiness=frame['readiness'],fits=certs,no_new_fit=True,related_adaptive_TRAIN_not_pristine=True)


def qualify():
    class Toy:
        den={z:[I.exact(F(1,2)),I.exact(F(1,2))] for z in core.LABELS}
        def mass(self,z,w):
            return I.exact(F(1,16))
    profiles={0:Toy()}
    def row(words,i,p='owned-split'):
        return dict(line=' '.join(words),K=len(words),source_index=i,locus='ownedr.'+str(i),page='ownedr',group='owned',fold=0,policy=p)
    # Omitted actual first word may equal a target but is never a donor.
    tests=[row(['aa','ba','aa'],0),row(['ba','aa','aa'],1),row(['qa','aa','aa','ba'],2),row(['qa','aaaa','ba'],3)]
    a,b=[score(tests,profiles,q,lambda:None,lambda r:None) for q in (False,True)]
    science.compare(a,b);science.compare(a,json.loads(encode(a)))
    assert [r['observed_repeat_events'] for r in a['rows']]==[0,1,1,0]
    assert [r['opportunities'] for r in a['rows']]==[1,1,2,1]
    assert a['support']==dict(lines=4,groups=1,tailwords=9,opportunities=5)
    assert a['rows'][2]['unspaced_full_digest']==a['rows'][3]['unspaced_full_digest']
    changed=[row(['aa','ba','aa'],0),row(['aab','a','aa'],0)]
    c=score(changed,profiles,False,lambda:None,lambda r:None)
    assert c['rows'][0]['unspaced_full_digest']==c['rows'][1]['unspaced_full_digest']
    assert c['rows'][0]['omitted_first_digest']!=c['rows'][1]['omitted_first_digest']
    for mean,low,want in [('3','2.5','BOTH_POLICY_GROUP_ROBUST_REPEAT_OBSTRUCTION'),('3','1','BOTH_POLICY_COHORT_REPEAT_OBSTRUCTION'),('2','1','UNCERTAIN_GAP_REPEAT_EXTENSION_UNRESOLVED')]:
        d=dict(bootstrap=dict(summary=dict(mean_bound_fraction=mean,low_bound_fraction=low)))
        assert decision(dict(a=d,b=d))==want
    d=dict(bootstrap=dict(summary=dict(mean_bound_fraction='3',low_bound_fraction='2.5')));e=copy.deepcopy(d);e['bootstrap']['summary']['mean_bound_fraction']='1';assert decision(dict(a=d,b=e))=='UNCERTAIN_GAP_REPEAT_EXTENSION_UNRESOLVED'
    from tests.test_q_uncertain_spacing import fixture
    packet,scope,split=fixture()
    for audit in (False,True):
        out=paired.layout.project(packet,scope,split,audit);assert out['readiness']['ready']
    bad=copy.deepcopy(packet);g=bad['selected'][0]['group'];bad_split=copy.deepcopy(split);bad_split[g]['split']='val'
    for s in (bad_split,split):
        sc=copy.deepcopy(scope)
        if s is split:sc['fit_groups'][str(bad['selected'][0]['fold'])].append(g)
        try:paired.layout.project(bad,sc,s)
        except ValueError:pass
        else:raise AssertionError('scope expansion')
    return dict(status='PASS',source_payload_reads=0,policy_specific_first_omission=True,never_actual_first_donor=True,independent_seen_mass_comparison=True,paired_bootstrap_and_JSON=True,threshold_conjunction=True,role_and_query_fold_refusals=True,unchanged_qualified_probability_core=True)


def main(audit,owned):
    if owned:
        d=Path(OUT)/'qualification'/str(time.time_ns());d.mkdir(parents=True)
        (d/'started.json').write_text(json.dumps(dict(code_sha256=base.sha('tools/E1558.py'),source_payload_reads=0)))
        try:
            start=time.monotonic();r=qualify()|dict(seconds=time.monotonic()-start);(d/'complete.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(path=str(d),**r)));return
        except BaseException as e:(d/'original_failure.json').write_text(json.dumps(dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0)));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS';ph='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1558.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    start=time.monotonic();peak=0;consumed=[];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph]))
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180,'TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'MEMORY_CAP'
    try:
        containers={}
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            for path,h in SOURCES[ph].items():
                budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();containers[path]=json.loads(archive.read_once(path,h,cap=64*1024**2))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            r=evaluate(containers,reg['scope'],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();r=json.loads(encode(r));assert len(encode(r))<=32*1024**2;maximum=None
        if audit:
            p=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={p:base.sha(p)};maximum=science.compare(r,base.readgz(p))
        p=OUT+f'/{ph}.json.gz';base.write(p,r,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=r['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--owned' in sys.argv)
