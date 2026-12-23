"""Unchanged facing-count/current test within exactstanding reusedVALscope."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import io,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1307 as scope
from tools import E1524 as previous
from tools.E1519_cost import working_set
from tools.E1520 import compare
base,archive,encode=previous.base,previous.archive,previous.encode;core=previous.core;old=core.old
OUT='results/E1525';REG='data/metadata/E1525_registration.json';AUTH='data/metadata/E1525_standing_authority_application.json';PROTOCOL='experiments/E1525_FACING_COUNT_CURRENT_VAL_PROTOCOL.md';GRANT='data/metadata/standing_reused_EVA_VAL_authority_20261031.json'
EXPECTED={'ZL_EVA':(307,2022,10962),'IT_EVA':(702,5130,26562)}


def project(parsed,grant,split,audit,budget,polys,checkpoint):
    words=sorted({w for r in parsed for w in r['tail'].split(' ')});index={w:i for i,w in enumerate(words)};flags=[int(w[0]=='q')+2*int(w[-1]=='y') for w in words] if audit else [int(w.startswith('q'))+2*int(w.endswith('y')) for w in words];features=[dict(word_digest=sha256(w.encode()).hexdigest(),length=len(w),flags=f) for w,f in zip(words,flags,strict=True)];records=[];jobs=[];variable=0;groups=set();states=0
    for row in parsed:
        budget();assert row['group'] in grant['groups'] and row['page'] in grant['pages'] and split[row['group']]['split']=='validation' and row['analysis_role']=='validation' and row['firstword_or_y_bit_given'] is False
        ws=row['tail'].split(' ');assert len(ws)==row['K']-1 and 2<=len(ws)<=63 and row['observed_glyphs']==sum(map(len,ws));identity={k:v for k,v in row.items() if k!='tail'};geometry=identity|dict(states=[index[w] for w in ws],lengths=list(map(len,ws)),tail_digest=sha256(encode(ws)).hexdigest(),fold=None,model_key='NONE_PARAMETER_FREE')
        graph=old.Graph(geometry,flags,audit,budget=budget);polys.graph(graph.states);ref=core.Reference(graph,audit,polys);states+=graph.states
        if ref.variance>0:variable+=1;groups.add(row['group'])
        record=identity|dict(fold=None,model_key='NONE_PARAMETER_FREE',tail_digest=geometry['tail_digest'],words=len(ws),junctions=len(ws)-1,actual_facing_count=ref.actual_J,observed_current=old.uniform.parts(geometry['states'],flags,audit)[2],conditional_expected_exact=str(ref.expected),conditional_variance_exact=str(ref.variance),conditional_flag_paths=str(ref.count),all_flag_paths=str(ref.flagpaths),wholeword_lift=str(ref.word_lift),unconditional_expected_exact=str(ref.unconditional_expected),polynomial=[list(map(str,[j,*values])) for j,values in sorted(ref.polynomial.items())],graph=dict(states=graph.states,hash=graph.hash,unique_assignments=str(graph.unique_assignments)))
        records.append(record);jobs.append((geometry,ref));checkpoint(dict(stage='ROW_CONDITIONAL_READY',row=record))
    return dict(records=records,features=features,support=dict(lines=len(parsed),tail_words=sum(r['K']-1 for r in parsed),all_groups=len({r['group'] for r in parsed}),conditional_variable_lines=variable,conditional_variable_groups=sorted(groups),summed_graph_states=states,passes=variable>=30 and len(groups)>=10)),jobs


def evaluate(read,audit,budget,checkpoint,grant):
    split=base.load('data/metadata/folio_split.json');parser=scope.transport.oracle.project if audit else scope.transport.production.project;parsed={v:parser(io.BytesIO(read(scope.val_path(v))),grant,split,base.ALPHABET) for v in base.VIEWS}
    assert all((len(rows),sum(r['K']-1 for r in rows),sum(r['observed_glyphs'] for r in rows))==EXPECTED[v] and {r['group'] for r in rows}==set(grant['groups']) for v,rows in parsed.items());polys=core.Budget(budget);ready={}
    try:
        for v,rows in parsed.items():ready[v]=project(rows,grant,split,audit,budget,polys,lambda row:checkpoint(row|dict(view=v)))
    except (core.Limit,old.StateCap) as e:return dict(outcome='UNASSESSABLE_PARTITION_LIMIT',reason=str(e),prepared_views={v:d[0] for v,d in ready.items()},all_source_identities={v:[{k:r[k] for k in ('source_index','locus','page','group')} for r in rows] for v,rows in parsed.items()})
    if not all(d[0]['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_CONDITIONAL_SUPPORT',views={v:d[0] for v,d in ready.items()})
    views={v:previous.analyze(d,audit,1525000+10000000*i,budget,lambda row:checkpoint(row|dict(view=v))) for i,(v,d) in enumerate(ready.items())};outcome=previous.decision(views);return dict(outcome=outcome if outcome=='UNRESOLVED' else 'TRANSPORTED_'+outcome,views=views)


def selfcheck(audit):
    checks=previous.selfcheck(audit);grant=base.load(GRANT);reg={k:grant[k] for k in ('sources','groups','pages')}|dict(passes_per_file=dict(producer=1,auditor=1));auth=reg|dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True);scope.check_scope(reg,grant,auth)
    for changed in [reg|dict(groups=grant['groups']+['f57']),reg|dict(pages=grant['pages']+['f57r']),reg|dict(passes_per_file=dict(producer=2,auditor=1)),reg|dict(sources=grant['sources']|{'outside':'0'*64})]:
        try:scope.check_scope(changed,grant,auth)
        except AssertionError:pass
        else:raise AssertionError('standing boundary expansion accepted')
    toygrant=dict(groups=['ownedval'],pages=['f8r']);split={'ownedval':dict(split='validation',pages=['f8r'])};records=[]
    for i,w in enumerate(('aa','qa','ay','qy','aa','ay','qy'),1):records.append(dict(source_index=0,locus='f8r.1',index=i,page='f8r',group='ownedval',base=list(w[1:] if w.startswith('q') else w),role='UNUSED',q=w.startswith('q'),y='UNUSED',excluded=False,analysis_role='validation'))
    raw=b''.join((json.dumps(r,separators=(',',':'))+'\n').encode() for r in records);parser=scope.transport.oracle.project if audit else scope.transport.production.project;peer=scope.transport.production.project if audit else scope.transport.oracle.project;rows=parser(io.BytesIO(raw),toygrant,split,base.ALPHABET);assert rows==peer(io.BytesIO(raw),toygrant,split,base.ALPHABET)
    bad=raw.replace(b'"ownedval"',b'"outside"',1).replace(b'"base":["a","a"]',b'"base":INVALID',1)
    try:parser(io.BytesIO(bad),toygrant,split,base.ALPHABET)
    except (ValueError,AssertionError) as error:assert not isinstance(error,json.JSONDecodeError)
    else:raise AssertionError('scope before spelling failed')
    outputs=[]
    for a in (False,True):d=project(rows,toygrant,split,a,lambda:None,core.Budget(),lambda x:None);outputs.append(previous.analyze(d,a,1525000,lambda:None,lambda x:None,replicas=7))
    assert compare(outputs[0],outputs[1])[0]<1e-8;compare(outputs[0],json.loads(encode(outputs[0])))
    try:project(rows,toygrant,{'ownedval':dict(split='train',pages=['f8r'])},audit,lambda:None,core.Budget(),lambda x:None)
    except AssertionError:pass
    else:raise AssertionError('queryrole changed to TRAIN')
    return checks|dict(standing_source_page_group_pass_limits=True,f57_refused=True,independent_parsers=True,scope_before_spelling=True,ledger_y_role_unused=True,owned_VAL_projection_reference_replay=True,no_query_fitting_or_TRAINfold=True)


def main(audit,preflight):
    checks=selfcheck(audit)
    if preflight:print(json.dumps(checks,sort_keys=True));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);auth=base.load(AUTH);grant=base.load(GRANT);scope.check_scope(reg,grant,auth);assert auth['registration_sha256']==base.sha(REG) and auth['standing_grant_sha256']==base.sha(GRANT) and auth['question_item_id']==grant['question_item_id'] and auth['code_sha256']==base.sha('tools/E1525.py');assert reg['scientific_checks']==checks and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,'tools/E1525.py','tools/E1524.py','tools/E1524_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    allowed=grant['sources'];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();consumed=[];peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<600,'TIME_CAP';size=working_set();peak=max(peak,size);assert size<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();return archive.read_once(path,allowed[path],cap=64*1024**2)
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<32*1024**2
            result=evaluate(read,audit,budget,checkpoint,grant)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            p=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={p:base.sha(p)};maximum=compare(result,base.readgz(p))
        assert len(encode(result))<64*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={output:base.sha(output)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
