"""Unchanged E1536 target, fullTRAIN laws and exact standing reused VAL scope."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum,log
from pathlib import Path
import io,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1536 as science,E1492 as prior,E1307 as scope
from tools.E1519_cost import working_set
base,archive,encode,compare=science.base,science.archive,science.encode,science.compare
OUT='results/E1537';REG='data/metadata/E1537_registration.json';AUTH='data/metadata/E1537_standing_authority_application.json';PROTOCOL='experiments/E1537_CROSS_LINE_VAL_PROTOCOL.md';GRANT=prior.GRANT
MODELS={ph:{f'results/E1492/TRAIN_{ph}.json.gz':h} for ph,h in [('producer','f80e3399eddbfaf367ef2bc30794d81829058753b936941eb38fcde2c3dc26a1'),('auditor','a5abfd7b518bff75d63b902a7df53f157fa522842f29e2a30fd3b0be68acc993')]}
EXPECTED={'ZL_EVA':(307,2022,10962,536),'IT_EVA':(702,5130,26562,980)}

def project(parsed,bundle,grant,split,audit,budget,checkpoint):
    q=prior.original.build_model(bundle,audit);lex=prior.frozen_lexical(q,bundle,audit);p=Fraction(bundle['prior_A_exact']);assert p==Fraction(len(bundle['class_groups']['A'])+1,sum(len(gs) for gs in bundle['class_groups'].values())+2)
    rows=[];seen=set();loci=set();maximum=0.
    for row in parsed:
        budget();assert row['group'] in grant['groups'] and row['page'] in grant['pages'] and split[row['group']]['split']=='validation' and row['analysis_role']=='validation' and row['firstword_or_y_bit_given'] is False
        i=row['source_index'];assert i not in seen and row['locus'] not in loci;seen.add(i);loci.add(row['locus']);ws=row['tail'].split(' ');assert len(ws)==row['K']-1 and 2<=len(ws)<=63 and sum(map(len,ws))==row['observed_glyphs'];B=[[c.word_log(w) for w in ws] for c in q.components];C=[[c.word_log(w) for w in ws] for c in lex.components];novel=[w not in bundle['counts'] for w in ws]
        for j,w in enumerate(ws):
            err=abs(science.lse([lp+C[z][j] for z,lp in enumerate(q.log_priors)],audit)-q.word_log(w));assert err<1e-10;maximum=max(maximum,err)
            if novel[j]:assert w not in lex.odds
        identity={k:v for k,v in row.items() if k!='tail'};r=identity|dict(fold=None,tail_digest=sha256(encode(ws)).hexdigest(),words=len(ws),word_digests=[sha256(w.encode()).hexdigest() for w in ws],novel_first=novel[0],novel_words=sum(novel),component_first=dict(glyph=[xs[0] for xs in B],lexical=[xs[0] for xs in C]),component_full=dict(glyph=[fsum(xs) for xs in B],lexical=[fsum(xs) for xs in C]),prior_exact=str(p));rows.append(r);checkpoint(dict(stage='QUERY_PROJECTED',row=r))
    pages=defaultdict(list)
    for r in rows:pages[r['page']].append(r)
    supported=[r for rs in pages.values() if len(rs)>1 for r in rs];nov=[r for r in supported if r['novel_first']];support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),observed_glyphs=sum(r['observed_glyphs'] for r in rows),novel_words=sum(r['novel_words'] for r in rows),groups=len({r['group'] for r in rows}),pages=len(pages),conditioned_targets=len(supported),conditioned_groups=len({r['group'] for r in supported}),novel_conditioned_targets=len(nov),novel_conditioned_groups=len({r['group'] for r in nov}),singleton_targets=sum(len(rs)==1 for rs in pages.values()),passes=len(supported)>=100 and len({r['group'] for r in supported})>=15 and len(nov)>=40 and len({r['group'] for r in nov})>=10)
    return dict(rows=rows,support=support,maximum_common_Q_error=maximum,training_parameter_identity=dict(prior_exact=str(p),train_groups=bundle['train_groups'],class_groups=bundle['class_groups'],lexical=bundle['lexical']))

def evaluate(read,audit,budget,checkpoint,grant):
    ph='auditor' if audit else 'producer';model=json.loads(read(next(iter(MODELS[ph]))));assert model['outcome']=='TRAIN_PARAMETERS';split=base.load('data/metadata/folio_split.json');prior.validate_groups(model,split,grant);parser=scope.transport.oracle.project if audit else scope.transport.production.project;ready={}
    for v in base.VIEWS:
        parsed=parser(io.BytesIO(read(scope.val_path(v))),grant,split,base.ALPHABET);assert {r['group'] for r in parsed}==set(grant['groups']);d=project(parsed,model['views'][v],grant,split,audit,budget,lambda r:checkpoint(r|dict(view=v)));s=d['support'];assert (s['lines'],s['tailwords'],s['observed_glyphs'],s['novel_words'])==EXPECTED[v] and s['groups']==17;ready[v]=d
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_CROSS_LINE_TARGET_SUPPORT',views=ready,exposure='VAL_EXPOSED_NEVER_TRAIN_DESIGN')
    views={v:science.analyze(d,audit,1537000+10000*i) for i,(v,d) in enumerate(ready.items())};outcome=science.decision(views);return dict(outcome='TRANSPORTED_'+outcome if outcome!='UNRESOLVED' else outcome,views=views,exposure='VAL_EXPOSED_NEVER_TRAIN_DESIGN')

def selfcheck():
    grant=base.load(GRANT);reg={k:grant[k] for k in ('sources','groups','pages')}|dict(passes_per_file=dict(producer=1,auditor=1));auth=reg|dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True);scope.check_scope(reg,grant,auth)
    for change in [reg|dict(groups=grant['groups']+['f57']),reg|dict(pages=grant['pages']+['f57r']),reg|dict(passes_per_file=dict(producer=2,auditor=1)),reg|dict(sources=grant['sources']|{'outside':'0'*64})]:
        try:scope.check_scope(change,grant,auth)
        except AssertionError:pass
        else:raise AssertionError('standing expansion accepted')
    toygrant=dict(groups=['ownedval'],pages=['f8r']);split={'ownedval':dict(split='validation',pages=['f8r'])};entries=[]
    for line,ws in enumerate((('aa','ay','qa'),('qa','qa','ay'),('aay','aa','ay'))):
        for j,w in enumerate(ws,1):entries.append(dict(source_index=line,locus='f8r.'+str(line),index=j,page='f8r',group='ownedval',base=list(w[1:] if w.startswith('q') else w),role='UNUSED',q=w.startswith('q'),y='UNUSED',excluded=False,analysis_role='validation'))
    raw=b''.join((json.dumps(r,separators=(',',':'))+'\n').encode() for r in entries);parsed=[parser(io.BytesIO(raw),toygrant,split,base.ALPHABET) for parser in (scope.transport.production.project,scope.transport.oracle.project)];assert parsed[0]==parsed[1]
    bad=raw.replace(b'"ownedval"',b'"outside"',1).replace(b'"base":["a","a"]',b'"base":INVALID',1)
    for parser in (scope.transport.production.project,scope.transport.oracle.project):
        try:parser(io.BytesIO(bad),toygrant,split,base.ALPHABET)
        except (ValueError,AssertionError) as e:assert not isinstance(e,json.JSONDecodeError)
        else:raise AssertionError('spelling parsed before scope')
    bundle=dict(alphabet=sorted(base.ALPHABET),counts=dict(aa=10,ay=10,qa=10),classes=dict(A=dict(aa=8,ay=4,qa=1),B=dict(aa=1,ay=4,qa=8)),class_groups=dict(A=['trainA'],B=['trainB']),prior_A_exact='1/2',train_groups=['trainA','trainB']);q=prior.original.build_model(bundle,False);bundle['lexical']=prior.science.Lexical(q,bundle['classes'],False).certificate;outputs=[]
    for audit in (False,True):outputs.append(science.analyze(project(parsed[audit],bundle,toygrant,split,audit,lambda:None,lambda r:None),audit,1537000))
    maximum=compare(*outputs);compare(outputs[0],json.loads(encode(outputs[0])))
    for kind in ('role','prior','certificate'):
        b=dict(bundle);sp=dict(split)
        if kind=='role':sp={'ownedval':dict(split='train',pages=['f8r'])}
        if kind=='prior':b['prior_A_exact']='2/3'
        if kind=='certificate':b['lexical']=dict(bundle['lexical'])|dict(bias=bundle['lexical']['bias']+.1)
        try:project(parsed[0],b,toygrant,sp,False,lambda:None,lambda r:None)
        except AssertionError:pass
        else:raise AssertionError('wrong '+kind)
    return dict(source_reads=0,inherited_E1536_math_and_conditionals_not_rerun=True,standing_expansions_refused=4,scope_before_spelling=True,independent_parsers_models_lexical_posteriors=True,frozen_bias_no_native_root=True,role_prior_certificate_barriers=True,full_JSON_bootstrap_replay=True,maximum_owned_delta=maximum)

def main(audit,qualify):
    if qualify:
        checks=selfcheck();base.write(OUT+'/owned_qualification.json',checks);print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);auth=base.load(AUTH);grant=base.load(GRANT);scope.check_scope(reg,grant,auth);assert auth['registration_sha256']==base.sha(REG) and auth['standing_grant_sha256']==base.sha(GRANT) and auth['question_item_id']==grant['question_item_id'] and auth['code_sha256']==base.sha('tools/E1537.py');assert reg['models']==MODELS and all(base.sha(p)==h for p,h in reg['bindings'].items());allowed=MODELS[ph]|grant['sources']
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,'tools/E1537.py','tools/E1536.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();peak=0;consumed=[]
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
