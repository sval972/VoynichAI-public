"""Unchanged conditional word-scaffold bound in exact standing VAL scope."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import inf,nextafter
from pathlib import Path
import io,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1559 as train,E1550 as legacy
from tools.E1519_cost import working_set
core,science,base,archive,encode=train.core,train.science,train.base,train.archive,train.encode
scope,GRANT,MODEL,MODEL_SHA=legacy.scope,legacy.GRANT,legacy.MODEL,legacy.MODEL_SHA
MODELS={p:{MODEL:MODEL_SHA} for p in ('producer','auditor')}
OUT='results/E1560';REG='data/metadata/E1560_registration.json';AUTH='data/metadata/E1560_standing_authority_application.json';PROTOCOL='experiments/E1560_SCAFFOLD_VAL_PROTOCOL.md'

def analyze(parsed,bundle,grant,split,audit,seed,budget,checkpoint):
    identities,q,p=legacy.prior.project(parsed,bundle,grant,split,audit);cert=bundle['lexical'];assert 0<cert['unseen_gate']<1 and abs(cert['prior']-float(p))<1e-12 and all(abs(x-1)<1e-12 for x in cert['normalizers']);models=dict(zip(('A','B'),q.components,strict=True));classes={z:Counter(bundle['classes'][z]) for z in ('A','B')};assert all(w in bundle['counts'] for c in classes.values() for w in c)
    profiles=core.six.Profiles(models,p,classes,cert['unseen_gate'],audit,budget);raw={r['source_index']:r for r in parsed};limit=max(len(w) for r in parsed for w in r['tail'].split(' '));scaffold=core.Scaffold(profiles,limit,audit,budget);groups={};rows=[]
    checkpoint(dict(stage='SCAFFOLD_READY',limit=limit,method=scaffold.certificate['method']))
    for identity in identities:
        budget();words=raw[identity['source_index']]['tail'].split(' ');d=core.tail(words,scaffold,audit,budget);row=identity|d;rows.append(row);g=groups.setdefault(identity['group'],dict(lines=0,opportunities=0,observed_repeat_events=0,upper_expected=0.,fully_given_targets=0));g['lines']+=1;g['opportunities']+=d['opportunities'];g['observed_repeat_events']+=d['observed_repeat_events'];g['fully_given_targets']+=d['fully_given_targets']
        if d['upper_expected']:g['upper_expected']=nextafter(g['upper_expected']+d['upper_expected'],inf)
        checkpoint({k:row[k] for k in ('source_index','locus','page','group','opportunities','observed_repeat_events','upper_expected','fully_given_targets')})
    for g in groups.values():
        gap=1000*(F(g['observed_repeat_events'])-F.from_float(g['upper_expected']))/g['opportunities'];g.update(gap_bound_fraction=str(gap),gap_lower=science.float_lower(gap),observed_rate=float(F(1000*g['observed_repeat_events'],g['opportunities'])),upper_expected_rate=float(core.I.divide(core.I.positive_mul(core.I.point(1000.),core.I.point(g['upper_expected'])),core.I.point(g['opportunities']))[1]) if g['upper_expected'] else 0.)
    return dict(rows=rows,groups=groups,bootstrap=science.exact_bootstrap(groups,seed,audit),six_profile_certificate=profiles.certificate,frozen_lexical_certificate=cert,scaffold_certificate={k:v for k,v in scaffold.certificate.items() if k!='method'},conditional_normalizers=[scaffold.details[k] for k in sorted(scaffold.details)],training_parameter_identity={k:bundle[k] for k in ('train_groups','class_groups','prior_A_exact')},support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),tailglyphs=sum(r['observed_glyphs'] for r in rows),groups=len(groups),opportunities=sum(r['opportunities'] for r in rows),repeat_events=sum(r['observed_repeat_events'] for r in rows),fully_given_targets=sum(r['fully_given_targets'] for r in rows)))


def decision(views):
    means=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in views.values());robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in views.values());return ('TRANSPORTED_GROUP_ROBUST_SCAFFOLD_BODY_OBSTRUCTION' if robust else 'TRANSPORTED_COHORT_SCAFFOLD_BODY_OBSTRUCTION') if means else 'SCAFFOLD_BODY_TRANSPORT_UNRESOLVED'


def evaluate(read,audit,budget,checkpoint,grant):
    model=json.loads(read(MODEL));assert model['outcome']=='TRAIN_PARAMETERS';split=base.load('data/metadata/folio_split.json');legacy.prior.prior.validate_groups(model,split,grant);parser=scope.transport.oracle.project if audit else scope.transport.production.project;views={}
    for i,v in enumerate(base.VIEWS):
        parsed=parser(io.BytesIO(read(scope.val_path(v))),grant,split,base.ALPHABET);assert {r['group'] for r in parsed}==set(grant['groups']);d=analyze(parsed,model['views'][v],grant,split,audit,1560000+i*10000,budget,lambda r:checkpoint(r|dict(view=v)));s=d['support'];assert (s['lines'],s['tailwords'],s['tailglyphs'],s['groups'],s['opportunities'],s['repeat_events'])==({'ZL_EVA':(307,2022,10962,17,1715,51),'IT_EVA':(702,5130,26562,17,4428,151)}[v]);views[v]=d
    return dict(outcome=decision(views),views=views,exposure='VAL_EXPOSED_NEVER_TRAIN_DESIGN',no_query_fit=True,original_MS_word1_unused=True,first_retained_word_and_current_length_first_last_given=True,canonical_model_same_file_both_phases=True,not_pristine_confirmation=True,no_fullword_model_acceptance=True)

def qualify():
    start=time.monotonic();grant=base.load(GRANT);reg={k:grant[k] for k in ('sources','groups','pages')}|dict(passes_per_file=dict(producer=1,auditor=1));auth=reg|dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True);scope.check_scope(reg,grant,auth)
    for changed in (reg|dict(groups=grant['groups']+['f57']),reg|dict(pages=grant['pages']+['f57r']),reg|dict(sources=grant['sources']|{'outside':'0'*64}),reg|dict(passes_per_file=dict(producer=2,auditor=1))):
        try:scope.check_scope(changed,grant,auth)
        except AssertionError:pass
        else:raise AssertionError('expanded standing scope')
    toygrant=dict(groups=['ownedval'],pages=['f8r']);split={'ownedval':dict(split='validation',pages=['f8r'])};entries=[]
    for line,words in enumerate((('aaa','aya','aaa'),('qa','qn','qa'),('aa','aaa','aya'))):
        for j,w in enumerate(words,1):entries.append(dict(source_index=line,locus=f'f8r.{line}',index=j,page='f8r',group='ownedval',base=list(w[1:] if w.startswith('q') else w),role='UNUSED',q=w.startswith('q'),y='UNUSED',excluded=False,analysis_role='validation'))
    raw=b''.join((json.dumps(r,separators=(',',':'))+'\n').encode() for r in entries);parsers=(scope.transport.production.project,scope.transport.oracle.project);parsed=[p(io.BytesIO(raw),toygrant,split,base.ALPHABET) for p in parsers];assert parsed[0]==parsed[1];bad=raw.replace(b'"ownedval"',b'"outside"',1).replace(b'"base":["a","a","a"]',b'"base":INVALID',1)
    for parser in parsers:
        try:parser(io.BytesIO(bad),toygrant,split,base.ALPHABET)
        except (ValueError,AssertionError) as e:assert not isinstance(e,json.JSONDecodeError)
        else:raise AssertionError('body before scope')
    bundle=dict(alphabet=sorted(base.ALPHABET),counts=dict(aa=10,ay=10,qa=10),classes=dict(A=dict(aa=8,ay=4,qa=1),B=dict(aa=1,ay=4,qa=8)),class_groups=dict(A=['trainA'],B=['trainB']),prior_A_exact='1/2',train_groups=['trainA','trainB'],lexical=dict(unseen_gate=.5,prior=.5,normalizers=[1.,1.]));outputs=[]
    def budget():assert time.monotonic()-start<90 and working_set()<256*1024**2
    for audit in (False,True):
        d=analyze(parsed[audit],bundle,toygrant,split,audit,1560000,budget,lambda r:None);assert d['support']['opportunities']==6 and sum(g['observed_repeat_events'] for g in d['groups'].values())==2;assert d['rows'][0]['targets'][1]['event']==1;assert d['support']['fully_given_targets']==2;outputs.append(json.loads(encode(d)))
    maximum=science.compare(*outputs);science.compare(outputs[0],json.loads(encode(outputs[0])))
    for b,sp in ((bundle|dict(prior_A_exact='2/3'),split),(bundle,{'ownedval':dict(split='train',pages=['f8r'])})):
        try:legacy.prior.project(parsed[0],b,toygrant,sp,False)
        except AssertionError:pass
        else:raise AssertionError('role/prior')
    for means,lows,label in (([3,3],[2.5,2.5],'TRANSPORTED_GROUP_ROBUST_SCAFFOLD_BODY_OBSTRUCTION'),([3,3],[1,2.5],'TRANSPORTED_COHORT_SCAFFOLD_BODY_OBSTRUCTION'),([1,3],[0,2.5],'SCAFFOLD_BODY_TRANSPORT_UNRESOLVED')):
        views={str(i):dict(bootstrap=dict(summary=dict(mean_bound_fraction=str(m),low_bound_fraction=str(l)))) for i,(m,l) in enumerate(zip(means,lows,strict=True))};assert decision(views)==label
    budget();return dict(status='PASS',source_payload_reads=0,seconds=time.monotonic()-start,maximum_owned_delta=maximum,standing_expansions_refused=4,identity_before_spelling=True,supplied_scaffold_and_shortwords=True,query_role_prior_refused=True,proper_unknown_six_profile_path=True,all_decisions_JSON_and_group_arithmetic=True,old_entrypoint_or_qualification_not_rerun=True)

def main():
    if '--owned' in sys.argv:
        path=OUT+'/qualification/'+str(time.time_ns());base.write(path+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1560.py')))
        try:r=qualify();base.write(path+'/complete.json',r);print(json.dumps(r|dict(receipt=path+'/complete.json')));return
        except BaseException as e:base.write(path+'/failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    audit='--audit' in sys.argv;phase='auditor' if audit else 'producer';reg=base.load(REG);auth=base.load(AUTH);grant=base.load(GRANT);scope.check_scope(reg,grant,auth);assert reg['models']==MODELS and auth['registration_sha256']==base.sha(REG) and auth['standing_grant_sha256']==base.sha(GRANT) and auth['code_sha256']==base.sha('tools/E1560.py');assert all(base.sha(p)==h for p,h in reg['bindings'].items());freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,'tools/E1560.py','tools/E1559_core.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    allowed=reg['sources']|MODELS[phase];base.write(OUT+f'/{phase}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();peak=0;consumed=[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180,'TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();return archive.read_once(path,allowed[path],cap=64*1024**2)
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint,grant)
        assert set(consumed)==set(allowed);budget();result=json.loads(encode(result));maximum=None
        if audit:
            p=OUT+'/producer.json.gz';pr=base.load(OUT+'/producer_complete.json');assert pr['freeze_commit']==freeze and pr['outputs']=={p:base.sha(p)};maximum=science.compare(result,base.readgz(p))
        assert len(encode(result))<32*1024**2;p=OUT+f'/{phase}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise

if __name__=='__main__':main()
