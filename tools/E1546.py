"""Transport E1545's unchanged envelope under existing exact standing authority."""
from fractions import Fraction as F
from hashlib import sha256
from math import inf,nextafter
from pathlib import Path
import io,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1545 as science,E1544 as prior
from tools.E1519_cost import working_set
base,archive,encode=science.base,science.archive,science.encode
scope,MODELS,GRANT=prior.scope,prior.MODELS,prior.GRANT
OUT='results/E1546';REG='data/metadata/E1546_registration.json';AUTH='data/metadata/E1546_standing_authority_application.json';PROTOCOL='experiments/E1546_SEEN_WORD_VAL_PROTOCOL.md'


def analyze(parsed,bundle,grant,split,audit,seed,budget,checkpoint):
    identities,q,p=prior.project(parsed,bundle,grant,split,audit);models=dict(zip(('A','B'),q.components,strict=True));caches={z:{} for z in models};groups={};rows=[];raw={r['source_index']:r for r in parsed}
    for r in identities:
        budget();ws=raw[r['source_index']]['tail'].split(' ');result=science.tail_bounds(ws,models,audit,caches,budget);g=groups.setdefault(r['group'],dict(lines=0,opportunities=0,observed_repeat_events=0,upper_expected_repeat_events=0.));g['lines']+=1;g['opportunities']+=result['opportunities'];g['observed_repeat_events']+=result['observed_repeat_events'];up=result['upper_expected_repeat_events']
        if up:g['upper_expected_repeat_events']=nextafter(g['upper_expected_repeat_events']+up,inf)
        rows.append(r|result);checkpoint(dict(source_index=r['source_index'],group=r['group'],opportunities=result['opportunities'],observed_repeat_events=result['observed_repeat_events'],upper_expected_repeat_events=up))
    for g in groups.values():
        gap=1000*(F(g['observed_repeat_events'])-F.from_float(g['upper_expected_repeat_events']))/g['opportunities'];g['gap_bound_fraction']=str(gap);g['gap_lower']=science.science.float_lower(gap);g['observed_rate']=float(F(1000*g['observed_repeat_events'],g['opportunities']));g['upper_expected_rate']=float(science.I.divide(science.I.positive_mul(science.I.point(1000),science.I.point(g['upper_expected_repeat_events'])),science.I.point(g['opportunities']))[1]) if g['upper_expected_repeat_events'] else 0.
    return dict(rows=rows,groups=groups,bootstrap=science.science.exact_bootstrap(groups,seed,audit),support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),tailglyphs=sum(r['observed_glyphs'] for r in rows),groups=len(groups),opportunities=sum(r['opportunities'] for r in rows)),original_prior_verified_unused=str(p),training_parameter_identity={k:bundle[k] for k in ('train_groups','class_groups','prior_A_exact')})


def evaluate(read,audit,budget,checkpoint,grant):
    ph='auditor' if audit else 'producer';model=json.loads(read(next(iter(MODELS[ph]))));assert model['outcome']=='TRAIN_PARAMETERS';split=base.load('data/metadata/folio_split.json');prior.prior.validate_groups(model,split,grant);parser=scope.transport.oracle.project if audit else scope.transport.production.project;views={}
    for i,v in enumerate(base.VIEWS):
        parsed=parser(io.BytesIO(read(scope.val_path(v))),grant,split,base.ALPHABET);assert {r['group'] for r in parsed}==set(grant['groups']);d=analyze(parsed,model['views'][v],grant,split,audit,1546000+i*10000,budget,lambda r:checkpoint(r|dict(view=v)));s=d['support'];assert (s['lines'],s['tailwords'],s['tailglyphs'],s['groups'],s['opportunities'])==({'ZL_EVA':(307,2022,10962,17,1715),'IT_EVA':(702,5130,26562,17,4428)}[v]);views[v]=d
    means=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in views.values());robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in views.values());outcome=('TRANSPORTED_GROUP_ROBUST_SEQUENTIAL_OBSTRUCTION' if robust else 'TRANSPORTED_COHORT_SEQUENTIAL_OBSTRUCTION') if means else 'SEQUENTIAL_TRANSPORT_UNRESOLVED';return dict(outcome=outcome,views=views,exposure='VAL_EXPOSED_NEVER_TRAIN_DESIGN',no_query_fit=True,initialword_currentq_given=True)


def qualify():
    start=time.monotonic();grant=base.load(GRANT);reg={k:grant[k] for k in ('sources','groups','pages')}|dict(passes_per_file=dict(producer=1,auditor=1));auth=reg|dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True);scope.check_scope(reg,grant,auth)
    for changed in (reg|dict(groups=grant['groups']+['f57']),reg|dict(pages=grant['pages']+['f57r']),reg|dict(sources=grant['sources']|{'outside':'0'*64}),reg|dict(passes_per_file=dict(producer=2,auditor=1))):
        try:scope.check_scope(changed,grant,auth)
        except AssertionError:pass
        else:raise AssertionError('expanded standing scope')
    toygrant=dict(groups=['ownedval'],pages=['f8r']);split={'ownedval':dict(split='validation',pages=['f8r'])};entries=[]
    for line,ws in enumerate((('aa','aa','aa'),('qa','qa','ay'),('ay','aa','ay'))):
        for j,w in enumerate(ws,1):entries.append(dict(source_index=line,locus=f'f8r.{line}',index=j,page='f8r',group='ownedval',base=list(w[1:] if w.startswith('q') else w),role='UNUSED',q=w.startswith('q'),y='UNUSED',excluded=False,analysis_role='validation'))
    raw=b''.join((json.dumps(r,separators=(',',':'))+'\n').encode() for r in entries);parsers=(scope.transport.production.project,scope.transport.oracle.project);parsed=[p(io.BytesIO(raw),toygrant,split,base.ALPHABET) for p in parsers];assert parsed[0]==parsed[1]
    malformed=raw.replace(b'"ownedval"',b'"outside"',1).replace(b'"base":["a","a"]',b'"base":INVALID',1)
    for p in parsers:
        try:p(io.BytesIO(malformed),toygrant,split,base.ALPHABET)
        except (ValueError,AssertionError) as e:assert not isinstance(e,json.JSONDecodeError)
        else:raise AssertionError('body before scope')
    bundle=dict(alphabet=sorted(base.ALPHABET),counts=dict(aa=10,ay=10,qa=10),classes=dict(A=dict(aa=8,ay=4,qa=1),B=dict(aa=1,ay=4,qa=8)),class_groups=dict(A=['trainA'],B=['trainB']),prior_A_exact='1/2',train_groups=['trainA','trainB']);outputs=[]
    def budget():assert time.monotonic()-start<90 and working_set()<256*1024**2
    for audit in (False,True):
        r=analyze(parsed[audit],bundle,toygrant,split,audit,1546000,budget,lambda x:None);assert r['support']['opportunities']==6 and sum(g['observed_repeat_events'] for g in r['groups'].values())==4;outputs.append(r)
    maximum=science.science.compare(*outputs);science.science.compare(outputs[0],json.loads(encode(outputs[0])))
    for b,sp in ((bundle|dict(prior_A_exact='2/3'),split),(bundle,{'ownedval':dict(split='train',pages=['f8r'])})):
        try:prior.project(parsed[0],b,toygrant,sp,False)
        except AssertionError:pass
        else:raise AssertionError('role/prior')
    budget();return dict(status='PASS',source_payload_reads=0,seconds=time.monotonic()-start,maximum_owned_delta=maximum,standing_expansions_refused=4,identity_before_spelling=True,independent_parsers_and_sequential_envelopes=True,duplicate_event_denominators=True,role_prior_refusal=True,JSON_group_replay=True,old_qualification_or_worker_not_rerun=True)


def main(audit,owned):
    if owned:
        base.write(OUT+'/owned_started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1546.py')))
        try:r=qualify();base.write(OUT+'/owned_qualification.json',r);print(json.dumps(r));return
        except BaseException as e:base.write(OUT+'/owned_original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0,no_rerun=True));raise
    reg=base.load(REG);auth=base.load(AUTH);grant=base.load(GRANT);scope.check_scope(reg,grant,auth);assert auth['registration_sha256']==base.sha(REG) and auth['standing_grant_sha256']==base.sha(GRANT) and auth['question_item_id']==grant['question_item_id'] and auth['code_sha256']==base.sha('tools/E1546.py');assert reg['models']==MODELS and all(base.sha(p)==h for p,h in reg['bindings'].items());ph='auditor' if audit else 'producer';allowed=MODELS[ph]|grant['sources'];freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,'tools/E1546.py','tools/E1545.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();peak=0;consumed=[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<120,'TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();return archive.read_once(path,allowed[path],cap=64*1024**2)
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint,grant)
        assert set(consumed)==set(allowed);budget();result=json.loads(encode(result));maximum=None
        if audit:
            p=OUT+'/producer.json.gz';r=base.load(OUT+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={p:base.sha(p)};maximum=science.science.compare(result,base.readgz(p))
        assert len(encode(result))<32*1024**2;p=OUT+f'/{ph}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--owned' in sys.argv)
