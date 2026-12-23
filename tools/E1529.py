"""Unchanged profile scale transport: exact standing ledger scope, fixed TRAIN laws."""
from collections import Counter,defaultdict
from fractions import Fraction as Fr
from hashlib import sha256
from math import fsum,log
from pathlib import Path
import io,json,subprocess,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1528 as science,E1507 as train,E1492 as prior_scope,E1307 as scope
from tools.E1519_cost import working_set
base,archive,encode,compare=science.base,science.archive,science.encode,science.compare
OUT='results/E1529';REG='data/metadata/E1529_registration.json';AUTH='data/metadata/E1529_standing_authority_application.json';PROTOCOL='experiments/E1529_PAGE_PROFILE_VAL_PROTOCOL.md';GRANT=train.counts.GRANT
MODELS={ph:{f'results/E1507/{ph}.json.gz':h} for ph,h in [('producer','0181b8aef91d17a34dc0811b8b08d845f4a6a166cad6be62dbe17680587b71e8'),('auditor','165abeebca242eea16ce326a5ec467b93d20020160d202bc9e57748abb8e2f52')]}
EXPECTED={'ZL_EVA':(307,2022,10962),'IT_EVA':(702,5130,26562)}


def project(parsed,bundle,grant,split,audit,budget,checkpoint):
    q=train.counts.build_model(bundle,audit);p=Fr(bundle['prior_A_exact']);assert p==Fr(len(bundle['class_groups']['A'])+1,sum(len(gs) for gs in bundle['class_groups'].values())+2);tables=[bundle['components'][z]['table']['F'] for z in ('A','B')]
    for z in ('A','B'):
        certificate=bundle['components'][z];F=certificate['table']['F'];py=certificate['mass']['ending'];pq=certificate['mass']['initial'];assert max(abs(fsum(F[y][j]*pq[j] for j in range(2))-1) for y in range(2))<1e-10 and max(abs(fsum(py[y]*F[y][j] for y in range(2))-1) for j in range(2))<1e-10
    rows=[];maxerror=0.;seen=set();loci=set()
    for row in parsed:
        budget();assert row['group'] in grant['groups'] and row['page'] in grant['pages'] and split[row['group']]['split']=='validation' and row['analysis_role']=='validation' and row['firstword_or_y_bit_given'] is False
        assert row['source_index'] not in seen and row['locus'] not in loci;seen.add(row['source_index']);loci.add(row['locus']);ws=row['tail'].split(' ');assert len(ws)==row['K']-1 and 2<=len(ws)<=63 and sum(map(len,ws))==row['observed_glyphs'];cs=[]
        flags=[int(w[0]=='q')+2*int(w[-1]=='y') for w in ws] if audit else [int(w.startswith('q'))+2*int(w.endswith('y')) for w in ws];counts=Counter((a>>1,b&1) for a,b in zip(flags,flags[1:]))
        for c,F in zip(q.components,tables,strict=True):
            edge=fsum(m*log(F[y][b]) for (y,b),m in counts.items()) if audit else fsum(log(F[a>>1][b&1]) for a,b in zip(flags,flags[1:]));cs.append(fsum(c.word_log(w) for w in ws)+edge)
        line_log=science.lse([a+b for a,b in zip(q.log_priors,cs,strict=True)],audit);params=[dict(base=c,F=np.asarray(F)) for c,F in zip(q.components,tables,strict=True)];direct=train.old.core.prefixes(ws,params,q.log_priors,'DIRECTED',audit)[-1];error=abs(line_log-direct);assert error<1e-9;maxerror=max(maxerror,error)
        identity={k:v for k,v in row.items() if k!='tail'};r=identity|dict(fold=None,model_key='FULLTRAIN_SAME_ESTIMATOR',words=len(ws),tail_digest=sha256(encode(ws)).hexdigest(),component_log_density=cs,original_line_log_density=line_log,prior_exact=str(p));rows.append(r);checkpoint(dict(stage='LINE_PROJECTED',row=r))
    pages=defaultdict(list)
    for r in rows:pages[r['page']].append(r)
    informative=[p for p,rs in pages.items() if len(rs)>=2 and sum(abs(r['component_log_density'][0]-r['component_log_density'][1])>1e-9 for r in rs)>=2];groups=sorted({r['group'] for p in informative for r in pages[p]});support=dict(lines=len(rows),tail_words=sum(r['words'] for r in rows),groups=len({r['group'] for r in rows}),pages=len(pages),informative_pages=informative,informative_groups=groups,passes=len(informative)>=20 and len(groups)>=15)
    return dict(rows=rows,support=support,maximum_original_line_error=maxerror,training_parameter_identity=dict(prior_exact=str(p),train_groups=bundle['train_groups'],class_groups=bundle['class_groups'],components=bundle['components']))


def evaluate(read,audit,budget,checkpoint,grant):
    ph='auditor' if audit else 'producer';model=json.loads(read(next(iter(MODELS[ph]))));assert model['outcome']=='TRAIN_CURRENT_PARAMETERS';split=base.load('data/metadata/folio_split.json');prior_scope.validate_groups(model,split,grant);parser=scope.transport.oracle.project if audit else scope.transport.production.project;ready={}
    for v in base.VIEWS:
        parsed=parser(io.BytesIO(read(scope.val_path(v))),grant,split,base.ALPHABET);assert (len(parsed),sum(r['K']-1 for r in parsed),sum(r['observed_glyphs'] for r in parsed))==EXPECTED[v] and {r['group'] for r in parsed}==set(grant['groups']);ready[v]=project(parsed,model['views'][v],grant,split,audit,budget,lambda r:checkpoint(r|dict(view=v)))
    if not all(r['support']['passes'] for r in ready.values()):return dict(outcome='UNASSESSABLE_PAGE_PROFILE_SUPPORT',views=ready)
    views={v:science.analyze(r,audit,1527000+10000000*i,budget,lambda row:checkpoint(row|dict(view=v))) for i,(v,r) in enumerate(ready.items())};decision=science.decision(views);return dict(outcome='TRANSPORTED_'+decision if decision!='UNRESOLVED' else decision,views=views)


def selfcheck():
    grant=base.load(GRANT);reg={k:grant[k] for k in ('sources','groups','pages')}|dict(passes_per_file=dict(producer=1,auditor=1));auth=reg|dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True);scope.check_scope(reg,grant,auth)
    for changed in [reg|dict(groups=grant['groups']+['f57']),reg|dict(pages=grant['pages']+['f57r']),reg|dict(passes_per_file=dict(producer=2,auditor=1)),reg|dict(sources=grant['sources']|{'outside':'0'*64})]:
        try:scope.check_scope(changed,grant,auth)
        except AssertionError:pass
        else:raise AssertionError('standing expansion')
    toygrant=dict(groups=['ownedval'],pages=['f8r']);split={'ownedval':dict(split='validation',pages=['f8r'])};entries=[]
    for line,ws in enumerate((('aa','ay','qa'),('qa','qa','ay'))):
        for j,w in enumerate(ws,1):entries.append(dict(source_index=line,locus='f8r.'+str(line),index=j,page='f8r',group='ownedval',base=list(w[1:] if w.startswith('q') else w),role='UNUSED',q=w.startswith('q'),y='UNUSED',excluded=False,analysis_role='validation'))
    raw=b''.join((json.dumps(r,separators=(',',':'))+'\n').encode() for r in entries);parsed=[parser(io.BytesIO(raw),toygrant,split,base.ALPHABET) for parser in (scope.transport.production.project,scope.transport.oracle.project)];assert parsed[0]==parsed[1]
    bad=raw.replace(b'"ownedval"',b'"outside"',1).replace(b'"base":["a","a"]',b'"base":INVALID',1)
    for parser in (scope.transport.production.project,scope.transport.oracle.project):
        try:parser(io.BytesIO(bad),toygrant,split,base.ALPHABET)
        except (ValueError,AssertionError) as e:assert not isinstance(e,json.JSONDecodeError)
        else:raise AssertionError('spelling parsed before scope')
    bundle=dict(alphabet=sorted(base.ALPHABET),counts=dict(aa=10,ay=10,qa=10),classes=dict(A=dict(aa=8,ay=4,qa=1),B=dict(aa=1,ay=4,qa=8)),class_groups=dict(A=['trainA'],B=['trainB']),prior_A_exact='1/2',train_groups=['trainA','trainB'],components={z:dict(table=dict(F=[[1.,1.],[1.,1.]]),mass=dict(ending=[.5,.5],initial=[.5,.5])) for z in ('A','B')});outputs=[]
    for audit in (False,True):
        p=project(parsed[audit],bundle,toygrant,split,audit,lambda:None,lambda r:None);outputs.append(science.analyze(p,audit,1527000,lambda:None,lambda r:None))
    maximum=compare(*outputs)[0];compare(outputs[0],json.loads(encode(outputs[0])))
    try:project(parsed[0],bundle,toygrant,{'ownedval':dict(split='train',pages=['f8r'])},False,lambda:None,lambda r:None)
    except AssertionError:pass
    else:raise AssertionError('wrong query role')
    corrupt=bundle|dict(prior_A_exact='2/3')
    try:project(parsed[0],corrupt,toygrant,split,False,lambda:None,lambda r:None)
    except AssertionError:pass
    else:raise AssertionError('wrong training prior')
    return dict(inherited_finite_normalization=True,standing_boundary_refusal=True,scope_before_spelling=True,independent_parsers_and_productive_models=True,perline_prefix_density_identity=True,role_and_prior_barriers=True,full_JSON_bootstrap_replay=True,maximum_owned_delta=maximum)


def main(audit,qualify):
    if qualify:
        start=time.monotonic();checks=selfcheck();assert time.monotonic()-start<120 and working_set()<1024**3;base.write(OUT+'/owned_qualification.json',checks|dict(source_reads=0,seconds=time.monotonic()-start));print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);auth=base.load(AUTH);grant=base.load(GRANT);scope.check_scope(reg,grant,auth);assert auth['registration_sha256']==base.sha(REG) and auth['standing_grant_sha256']==base.sha(GRANT) and auth['question_item_id']==grant['question_item_id'] and auth['code_sha256']==base.sha('tools/E1529.py');assert reg['models']==MODELS and all(base.sha(p)==h for p,h in reg['bindings'].items());allowed=grant['sources']|MODELS[ph]
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,'tools/E1529.py','tools/E1528.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();consumed=[];peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180,'TIME_CAP';size=working_set();peak=max(peak,size);assert size<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();return archive.read_once(path,allowed[path],cap=64*1024**2)
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint,grant)
        assert set(consumed)==set(allowed);budget();result=json.loads(encode(result));maximum=None
        if audit:
            p=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={p:base.sha(p)};maximum=compare(result,base.readgz(p))
        assert len(encode(result))<32*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={output:base.sha(output)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--qualify' in sys.argv)
