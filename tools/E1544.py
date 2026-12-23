"""Unchanged all-signed capacity under the exact standing reused VAL grant."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from math import comb,inf,nextafter
from pathlib import Path
import io,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1543 as science,E1492 as prior,E1307 as scope
from tools.E1519_cost import working_set
base,archive,encode=science.base,science.archive,science.encode
OUT='results/E1544';REG='data/metadata/E1544_registration.json';AUTH='data/metadata/E1544_standing_authority_application.json';PROTOCOL='experiments/E1544_SIGNED_CAPACITY_VAL_PROTOCOL.md';GRANT=prior.GRANT
MODELS={ph:{f'results/E1492/TRAIN_{ph}.json.gz':h} for ph,h in [('producer','f80e3399eddbfaf367ef2bc30794d81829058753b936941eb38fcde2c3dc26a1'),('auditor','a5abfd7b518bff75d63b902a7df53f157fa522842f29e2a30fd3b0be68acc993')]}


def project(parsed,bundle,grant,split,audit):
    q=prior.original.build_model(bundle,audit);p=F(bundle['prior_A_exact']);assert p==F(len(bundle['class_groups']['A'])+1,sum(len(gs) for gs in bundle['class_groups'].values())+2);rows=[];seen=set();loci=set()
    for raw in parsed:
        assert raw['group'] in grant['groups'] and raw['page'] in grant['pages'] and split[raw['group']]['split']=='validation' and raw['analysis_role']=='validation' and raw['firstword_or_y_bit_given'] is False
        assert raw['source_index'] not in seen and raw['locus'] not in loci;seen.add(raw['source_index']);loci.add(raw['locus']);ws=raw['tail'].split(' ');assert len(ws)==raw['K']-1 and 2<=len(ws)<=63 and sum(map(len,ws))==raw['observed_glyphs'];counts=Counter(ws);repeats=sum(ws[i]==ws[j] for i in range(len(ws)) for j in range(i+1,len(ws))) if audit else sum(comb(n,2) for n in counts.values());rows.append({k:v for k,v in raw.items() if k!='tail'}|dict(words=len(ws),pairs=comb(len(ws),2),observed_repeats=repeats,tail_digest=sha256(encode(ws)).hexdigest()))
    return rows,q,p


def analyze(rows,q,p,audit,seed,budget,checkpoint):
    kernels={};I=science.I
    for z,b in zip(('A','B'),q.components,strict=True):
        budget();initial,first,body,letters=science.science.kernel(b);one=I.absorption(initial,first,body,letters,1,audit,budget);two=I.absorption(initial,first,body,letters,2,audit,budget);coeff=science.numeric_parameters(I.coefficients(one,two,initial,letters,audit));record=dict(ordinary_mass=one,collision_mass=two,coefficients=coeff,repeat_probability_upper={str(N):science.repeat_upper(N,coeff) for N in range(2,64)});kernels[z]=record;checkpoint(dict(stage='CLASS_CAPACITY_COMPLETE',label=z,record=record))
    groups={};output=[]
    for r in rows:
        budget();terms=[I.positive_mul(I.exact(prior),I.point(kernels[z]['repeat_probability_upper'][str(r['words'])])) for prior,z in ((p,'A'),(1-p,'B'))];upper=float(I.positive_mul(I.point(r['pairs']),I.positive_add(*terms))[1]);g=groups.setdefault(r['group'],dict(lines=0,pairs=0,observed_repeats=0,upper_expected_repeats=0.));g['lines']+=1;g['pairs']+=r['pairs'];g['observed_repeats']+=r['observed_repeats'];g['upper_expected_repeats']=nextafter(g['upper_expected_repeats']+upper,inf);output.append(r|dict(upper_expected_repeats=upper))
    for g in groups.values():
        gap=1000*(F(g['observed_repeats'])-F.from_float(g['upper_expected_repeats']))/g['pairs'];g['gap_bound_fraction']=str(gap);g['gap_lower']=science.science.float_lower(gap);g['observed_rate']=float(F(1000*g['observed_repeats'],g['pairs']));g['upper_expected_rate']=float(I.divide(I.positive_mul(I.point(1000),I.point(g['upper_expected_repeats'])),I.point(g['pairs']))[1])
    return dict(rows=output,kernels=kernels,groups=groups,prior_exact=str(p),bootstrap=science.science.exact_bootstrap(groups,seed,audit),support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),tailglyphs=sum(r['observed_glyphs'] for r in rows),groups=len(groups),pairs=sum(r['pairs'] for r in rows)))


def evaluate(read,audit,budget,checkpoint,grant):
    ph='auditor' if audit else 'producer';model=json.loads(read(next(iter(MODELS[ph]))));assert model['outcome']=='TRAIN_PARAMETERS';split=base.load('data/metadata/folio_split.json');prior.validate_groups(model,split,grant);parser=scope.transport.oracle.project if audit else scope.transport.production.project;views={}
    for i,v in enumerate(base.VIEWS):
        parsed=parser(io.BytesIO(read(scope.val_path(v))),grant,split,base.ALPHABET);assert {r['group'] for r in parsed}==set(grant['groups']);rows,q,p=project(parsed,model['views'][v],grant,split,audit);d=analyze(rows,q,p,audit,1544000+i*10000,budget,lambda r:checkpoint(r|dict(view=v)));s=d['support'];assert (s['lines'],s['tailwords'],s['tailglyphs'],s['groups'])==({'ZL_EVA':(307,2022,10962,17),'IT_EVA':(702,5130,26562,17)}[v]);d['training_parameter_identity']={k:model['views'][v][k] for k in ('train_groups','class_groups','prior_A_exact')};views[v]=d
    means=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in views.values());robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in views.values());outcome=('TRANSPORTED_GROUP_ROBUST_SIGNED_OBSTRUCTION' if robust else 'TRANSPORTED_COHORT_SIGNED_REPEAT_OBSTRUCTION') if means else 'SIGNED_TRANSPORT_UNRESOLVED'
    return dict(outcome=outcome,views=views,exposure='VAL_EXPOSED_NEVER_TRAIN_DESIGN',no_query_fit=True)


def qualify():
    start=time.monotonic();grant=base.load(GRANT);reg={k:grant[k] for k in ('sources','groups','pages')}|dict(passes_per_file=dict(producer=1,auditor=1));auth=reg|dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True);scope.check_scope(reg,grant,auth)
    for changed in (reg|dict(groups=grant['groups']+['f57']),reg|dict(pages=grant['pages']+['f57r']),reg|dict(sources=grant['sources']|{'outside':'0'*64}),reg|dict(passes_per_file=dict(producer=2,auditor=1))):
        try:scope.check_scope(changed,grant,auth)
        except AssertionError:pass
        else:raise AssertionError('scope expansion')
    toygrant=dict(groups=['ownedval'],pages=['f8r']);split={'ownedval':dict(split='validation',pages=['f8r'])};entries=[]
    for line,ws in enumerate((('aa','aa','qa'),('ay','qa','qa'),('aay','aa','ay'))):
        for j,w in enumerate(ws,1):entries.append(dict(source_index=line,locus=f'f8r.{line}',index=j,page='f8r',group='ownedval',base=list(w[1:] if w.startswith('q') else w),role='UNUSED',q=w.startswith('q'),y='UNUSED',excluded=False,analysis_role='validation'))
    raw=b''.join((json.dumps(r,separators=(',',':'))+'\n').encode() for r in entries);parsers=(scope.transport.production.project,scope.transport.oracle.project);parsed=[parser(io.BytesIO(raw),toygrant,split,base.ALPHABET) for parser in parsers];assert parsed[0]==parsed[1]
    bad=raw.replace(b'"ownedval"',b'"outside"',1).replace(b'"base":["a","a"]',b'"base":INVALID',1)
    for parser in parsers:
        try:parser(io.BytesIO(bad),toygrant,split,base.ALPHABET)
        except (ValueError,AssertionError) as e:assert not isinstance(e,json.JSONDecodeError)
        else:raise AssertionError('spelling before scope')
    bundle=dict(alphabet=sorted(base.ALPHABET),counts=dict(aa=10,ay=10,qa=10),classes=dict(A=dict(aa=8,ay=4,qa=1),B=dict(aa=1,ay=4,qa=8)),class_groups=dict(A=['trainA'],B=['trainB']),prior_A_exact='1/2');outputs=[]
    def budget():assert time.monotonic()-start<90 and working_set()<256*1024**2
    for audit in (False,True):
        rows,q,p=project(parsed[audit],bundle,toygrant,split,audit);assert len(rows)==3 and sum(r['observed_repeats'] for r in rows)==2;outputs.append(analyze(rows,q,p,audit,1544000,budget,lambda r:None))
    maximum=science.science.compare(*outputs);science.science.compare(outputs[0],json.loads(encode(outputs[0])))
    for b,sp in ((bundle|dict(prior_A_exact='2/3'),split),(bundle,{'ownedval':dict(split='train',pages=['f8r'])})):
        try:project(parsed[0],b,toygrant,sp,False)
        except AssertionError:pass
        else:raise AssertionError('role/prior')
    budget();return dict(status='PASS',source_payload_reads=0,seconds=time.monotonic()-start,maximum_owned_delta=maximum,standing_expansions_refused=4,identity_before_spelling=True,independent_parsers_and_repeat_counts=True,role_prior_refused=True,exact_group_bootstrap_and_JSON=True,E1543_bound_reused_without_old_qualification_or_worker=True)


def main(audit,owned):
    if owned:
        base.write(OUT+'/owned_started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1544.py')))
        try:r=qualify();base.write(OUT+'/owned_qualification.json',r);print(json.dumps(r));return
        except BaseException as e:base.write(OUT+'/owned_original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0,no_rerun=True));raise
    reg=base.load(REG);auth=base.load(AUTH);grant=base.load(GRANT);scope.check_scope(reg,grant,auth);assert auth['registration_sha256']==base.sha(REG) and auth['standing_grant_sha256']==base.sha(GRANT) and auth['question_item_id']==grant['question_item_id'] and auth['code_sha256']==base.sha('tools/E1544.py');assert reg['models']==MODELS and all(base.sha(p)==h for p,h in reg['bindings'].items());ph='auditor' if audit else 'producer';allowed=MODELS[ph]|grant['sources'];freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,'tools/E1544.py','tools/E1543.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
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
