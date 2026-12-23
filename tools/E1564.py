"""Frozen exact body-exchangeability diagnostic on standing reused VAL."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum
from pathlib import Path
import io,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1504 as train,E1307 as scope
from tools.E1519_cost import working_set
base,archive,encode,core=train.base,train.archive,train.encode,train.core
GRANT=scope.transport.GRANT;OUT='results/E1564';REG='data/metadata/E1564_registration.json';AUTH='data/metadata/E1564_standing_authority_application.json';PROTOCOL='experiments/E1564_BODY_ORDER_VAL_PROTOCOL.md'
EXPECTED={'ZL_EVA':(307,2022,10962),'IT_EVA':(702,5130,26562)}


def support_pass(s):return s['opportunities']>=100 and s['opportunity_groups']>=15 and s['mobile_lines']>=30 and s['mobile_groups']>=10


def prepare(parsed,grant,audit):
    assert {r['group'] for r in parsed}==set(grant['groups'])
    words=sorted({w for r in parsed for w in r['tail'].split(' ')});index={w:i for i,w in enumerate(words)}
    flags=[int(w[0]=='q')+2*int(w[-1]=='y') for w in words] if audit else [int(w.startswith('q'))+2*int(w.endswith('y')) for w in words]
    features=[dict(word_digest=sha256(w.encode()).hexdigest(),length=len(w),flags=f) for w,f in zip(words,flags,strict=True)];rows=[]
    for r in sorted(parsed,key=lambda r:r['source_index']):
        ws=r['tail'].split(' ');assert len(ws)==r['K']-1
        rows.append({k:r[k] for k in ('source_index','locus','page','group','original_derived_start','original_derived_end_exclusive')}|dict(states=[index[w] for w in ws],lengths=list(map(len,ws)),tail_digest=sha256(encode(ws)).hexdigest()))
    support=core.support(rows,flags,audit);support.update(lines=len(rows),groups=len({r['group'] for r in rows}),tail_words=sum(len(r['states']) for r in rows),tailglyphs=sum(sum(r['lengths']) for r in rows),word_types=len(words));support['passes']=support_pass(support)
    return dict(rows=rows,features=features,flags=flags,support=support)


def analyze(ready,audit,budget,checkpoint):
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_TRANSPORT_BODY_SUPPORT',views={v:dict(rows=d['rows'],features=d['features'],support=d['support']) for v,d in ready.items()})
    views={}
    for vi,(v,d) in enumerate(ready.items()):
        rows,flags=d['rows'],d['flags'];actual=core.groups(rows,[r['states'] for r in rows],flags,audit)
        expected=defaultdict(lambda:[Fraction() for _ in range(3)]);per_line=[]
        for row in rows:
            budget();value=core.expected(row,flags,audit);p=core.parts(row['states'],flags,audit)
            assert Fraction(p[2])-value[2]==Fraction(p[0])-value[0] and value[1]==p[1]
            per_line.append([str(x) for x in value])
            for j,x in enumerate(value):expected[row['group']][j]+=x
        assert all(xs[1]==actual[g][1] for g,xs in expected.items())
        data=[dict(group=g,glyphs=xs[3],gain_bits=float(1000*(Fraction(xs[2])-expected[g][2]))) for g,xs in sorted(actual.items())]
        sampler=base.reference_bootstrap if audit else base.bootstrap;bootstrap=sampler(data,1564000+10000*vi);references=[]
        for draw in range(199):
            budget();seed=1564000+10000*vi+draw;states=core.draw(rows,seed,audit)
            for row,ws in zip(rows,states,strict=True):
                assert [d['features'][i]['length'] for i in ws]==row['lengths']
                assert Counter(ws)==Counter(row['states']) and ws[0]==row['states'][0] and ws[-1]==row['states'][-1]
            groups=core.groups(rows,states,flags,audit)
            assert groups.keys()==actual.keys() and all(groups[g][3:]==actual[g][3:] and groups[g][1]==actual[g][1] for g in groups)
            item=dict(seed=seed,hash=sha256(encode([[r['source_index'],s] for r,s in zip(rows,states,strict=True)])).hexdigest(),groups=groups,rate=core.current.mean(groups,audit))
            references.append(item);checkpoint(dict(view=v,draw=draw,**item))
        point=core.current.mean(actual,audit);exact=fsum(1000*float(expected[g][2])/xs[3] for g,xs in sorted(actual.items()))/len(actual)
        assert abs(point-exact-bootstrap['summary']['mean'])<1e-10
        rates=[x['rate'] for x in references]
        views[v]=dict(rows=rows,features=d['features'],support=d['support'],observed_groups=actual,
            expected_groups={g:[str(x) for x in xs] for g,xs in expected.items()},expected_rows=per_line,
            observed_rate=point,exact_expected_rate=exact,delta_bootstrap=bootstrap,references=references,
            reference_summary=dict(mean=fsum(rates)/199,low=min(rates),high=max(rates),at_least_original=sum(x>=point for x in rates),at_most_original=sum(x<=point for x in rates)))
    return dict(outcome=decision(views),views=views)


def decision(views):
    def qualifies(sign):
        for d in views.values():
            s=d['delta_bootstrap']['summary'];r=d['reference_summary']
            if sign==1:
                if not (s['mean']>5 and s['low']>0 and r['at_least_original']==0):return False
            elif not (s['mean']< -5 and s['high']<0 and r['at_most_original']==0):return False
        return True
    small=all(d['delta_bootstrap']['summary']['low']>=-5 and d['delta_bootstrap']['summary']['high']<=5 for d in views.values())
    return 'TRANSPORTED_17GROUP_BODY_ORDER_EXCESS' if qualifies(1) else 'TRANSPORTED_17GROUP_BODY_ORDER_REVERSE' if qualifies(-1) else 'SMALL_BODY_RESIDUAL' if small else 'UNRESOLVED'


def evaluate(read,grant,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');parser=scope.transport.oracle.project if audit else scope.transport.production.project;ready={}
    for v in base.VIEWS:
        parsed=parser(io.BytesIO(read(scope.val_path(v))),grant,split,base.ALPHABET);d=prepare(parsed,grant,audit);s=d['support'];assert (s['lines'],s['tail_words'],s['tailglyphs'])==EXPECTED[v] and s['groups']==17;ready[v]=d;budget();checkpoint(dict(view=v,support=s))
    result=analyze(ready,audit,budget,checkpoint);result.update(exposure='VAL_PREVIOUSLY_EVALUATED_AND_AGGREGATE_POINTS_KNOWN',not_E1508_model_score_rescue=True,smaller_scope_support_adaptation=True,no_query_or_TRAIN_fit=True);return result


def qualify():
    grant=base.load(GRANT);reg={k:grant[k] for k in ('sources','groups','pages')}|dict(passes_per_file=dict(producer=1,auditor=1));auth=reg|dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True);scope.check_scope(reg,grant,auth)
    for changed in (reg|dict(groups=grant['groups']+['f57']),reg|dict(pages=grant['pages']+['f57r']),reg|dict(sources=grant['sources']|{'outside':'0'*64}),reg|dict(passes_per_file=dict(producer=2,auditor=1))):
        try:scope.check_scope(changed,grant,auth)
        except AssertionError:pass
        else:raise AssertionError('scope expansion')
    toygrant=dict(groups=['ownedval'],pages=['f8r']);split={'ownedval':dict(split='validation',pages=['f8r'])};entries=[]
    for line,ws in enumerate((('aa','aa','ay','qy','ad'),('aa','qa','qa','ay','qy'))):
        for j,w in enumerate(ws,1):entries.append(dict(source_index=line,locus=f'f8r.{line}',index=j,page='f8r',group='ownedval',base=list(w[1:] if w.startswith('q') else w),role='UNUSED',q=w.startswith('q'),y='UNUSED',excluded=False,analysis_role='validation'))
    raw=b''.join((json.dumps(r,separators=(',',':'))+'\n').encode() for r in entries);parsers=(scope.transport.production.project,scope.transport.oracle.project);parsed=[p(io.BytesIO(raw),toygrant,split,base.ALPHABET) for p in parsers];assert parsed[0]==parsed[1]
    bad=raw.replace(b'"ownedval"',b'"outside"',1).replace(b'"base":["a","a"]',b'"base":INVALID',1)
    for parser in parsers:
        try:parser(io.BytesIO(bad),toygrant,split,base.ALPHABET)
        except (ValueError,AssertionError) as e:assert not isinstance(e,json.JSONDecodeError)
        else:raise AssertionError('spelling before scope')
    outputs=[]
    for audit in (False,True):
        d=prepare(parsed[audit],toygrant,audit);assert d['support']['tail_words']==10 and not d['support']['passes'];assert analyze({'owned':d},audit,lambda:None,lambda r:None)['outcome']=='UNASSESSABLE_TRANSPORT_BODY_SUPPORT'
        assert [r['original_derived_start'] for r in d['rows']]==[0,5]
        # Only this invented fixture bypasses the native support gate.
        d['support']['passes']=True;out=analyze({'owned':d},audit,lambda:None,lambda r:None);outputs.append(json.loads(encode(out)));assert [(r['original_derived_start'],r['original_derived_end_exclusive']) for r in out['views']['owned']['rows']]==[(0,5),(5,10)]
    maximum=train.prior.strict_compare(*outputs)
    ok=dict(opportunities=100,opportunity_groups=15,mobile_lines=30,mobile_groups=10);assert support_pass(ok)
    for k in ok:assert not support_pass(ok|{k:ok[k]-1})
    def fake(mean,low,high,above,below):return dict(delta_bootstrap=dict(summary=dict(mean=mean,low=low,high=high)),reference_summary=dict(at_least_original=above,at_most_original=below))
    positive={v:fake(6,1,11,0,199) for v in ('a','b')};assert decision(positive)=='TRANSPORTED_17GROUP_BODY_ORDER_EXCESS'
    assert decision({v:fake(-6,-11,-1,199,0) for v in ('a','b')})=='TRANSPORTED_17GROUP_BODY_ORDER_REVERSE'
    assert decision({v:fake(0,-1,1,1,198) for v in ('a','b')})=='SMALL_BODY_RESIDUAL'
    for changed in (fake(5,1,11,0,199),fake(6,0,11,0,199),fake(6,1,11,1,198)):
        assert decision(positive|{'a':changed})=='UNRESOLVED'
    return dict(status='PASS',source_payload_reads=0,identity_before_spelling=True,independent_parsers=True,standing_scope_expansions_refused=4,original_tail_start_and_end_preserved=True,complete_owned_199draw_wrapper=True,exact_expectations_and_independent_shuffle=True,support_success_and_each_boundary_refused=True,maximum_owned_delta=maximum,reused_unchanged_E1504_math=True)


def main():
    if '--owned' in sys.argv:
        path=OUT+'/qualification/'+str(time.time_ns());base.write(path+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1564.py')))
        try:t=time.monotonic();r=qualify()|dict(seconds=time.monotonic()-t);base.write(path+'/complete.json',r);print(json.dumps(r|dict(receipt=path+'/complete.json')));return
        except BaseException as e:base.write(path+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    reg=base.load(REG);auth=base.load(AUTH);grant=base.load(GRANT);scope.check_scope(reg,grant,auth);assert auth['registration_sha256']==base.sha(REG) and auth['standing_grant_sha256']==base.sha(GRANT) and auth['question_item_id']==grant['question_item_id'] and auth['code_sha256']==base.sha('tools/E1564.py');assert all(base.sha(p)==h for p,h in reg['bindings'].items()) and base.load(reg['qualification'])['status']=='PASS'
    audit='--audit' in sys.argv;ph='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,'tools/E1564.py','tools/E1504_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=grant['sources']));start=time.monotonic();peak=0;consumed=[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<120,'TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in grant['sources'] and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=grant['sources'][path]))+'\n');journal.flush();return archive.read_once(path,grant['sources'][path],cap=64*1024**2)
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=json.loads(encode(evaluate(read,grant,audit,budget,checkpoint)))
        assert set(consumed)==set(grant['sources']);budget();maximum=None
        if audit:
            p=OUT+'/producer.json.gz';r=base.load(OUT+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={p:base.sha(p)};maximum=train.prior.strict_compare(result,base.readgz(p))
        assert len(encode(result))<=32*1024**2;p=OUT+f'/{ph}.json.gz';base.write(p,result,True);r=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',r);print(json.dumps(r))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main()
