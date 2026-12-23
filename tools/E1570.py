"""Joint-length reference on exact standing EVA scope, scalar grouping from spelling."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum
from pathlib import Path
import copy,io,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1307 as scope,E1504 as observation,E1566 as lifecycle,E1570_rules as rules
from tools.E1519_cost import working_set
base,archive,encode,core=observation.base,observation.archive,observation.encode,observation.core
GRANT=scope.transport.GRANT;OUT='results/E1570/VAL';REG='data/metadata/E1570_registration.json';AUTH='data/metadata/E1570_standing_authority_application.json';PROTOCOL='experiments/E1570_JOINT_LENGTH_TRANSPORT_PROTOCOL.md'
MODEL='results/E1570/rule_validation/producer_rules.json';MODEL_SHA='75e483c6a1654a84d3d385cb4737d34c405ea641c3617b96d22446036e0bf0e8';MODELS={ph:{MODEL:MODEL_SHA} for ph in ('producer','auditor')};EXPECTED={'ZL_EVA':(307,2022,10962),'IT_EVA':(702,5130,26562)}


def score_condition(ready,audit,budget,checkpoint):
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_CONDITION_SUPPORT',views={v:dict(rows=d['rows'],features=d['features'],support=d['support']) for v,d in ready.items()})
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
        sampler=base.reference_bootstrap if audit else base.bootstrap;bootstrap=sampler(data,1570000+10000*vi);references=[]
        for draw in range(199):
            budget();seed=1570000+10000*vi+draw;states=core.draw(rows,seed,audit)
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
    return 'CONDITIONAL_BODY_ORDER_EXCESS' if qualifies(1) else 'CONDITIONAL_BODY_ORDER_REVERSE' if qualifies(-1) else 'SMALL_BODY_RESIDUAL' if small else 'UNRESOLVED'


def prepare(parsed,source,bundle,models,audit):
    words=sorted({w for r in parsed for w in r['tail'].split(' ')});index={w:i for i,w in enumerate(words)};flags=[int(w[0]=='q')+2*int(w[-1]=='y') for w in words] if audit else [int(w.startswith('q'))+2*int(w.endswith('y')) for w in words];counts={};unmapped=[]
    for w in words:
        try:
            units,_=rules.encode_word(w,source,bundle['maps'],models,audit);count=sum(1 for _ in units) if audit else len(units);assert count>0;counts[w]=count
        except rules.UnmappedGroupingWord:unmapped.append(dict(word_digest=sha256(w.encode()).hexdigest(),reason='UNMAPPED_FROZEN_CANONICAL_GROUPING'))
    basefeatures=[dict(word_digest=sha256(w.encode()).hexdigest(),length=len(w),flags=f) for w,f in zip(words,flags,strict=True)];base_rows=[];identity_rows=[]
    for r in parsed:
        ws=r['tail'].split(' ');assert len(ws)==r['K']-1 and sum(map(len,ws))==r['observed_glyphs'] and r['analysis_role']=='validation';identity={k:r[k] for k in ('source_index','locus','page','group','original_derived_start','original_derived_end_exclusive')};identity.update(analysis_role='validation',tail_digest=sha256(encode(ws)).hexdigest());base_rows.append(identity|dict(states=[index[w] for w in ws],lengths=list(map(len,ws))));identity_rows.append(identity|dict(words=len(ws),unit_counts=[counts.get(w) for w in ws]))
    receipt=dict(lines=len(parsed),groups=len({r['group'] for r in parsed}),tail_words=sum(r['K']-1 for r in parsed),EVA_codepoints=sum(r['observed_glyphs'] for r in parsed),word_types=len(words),mapped_wordtypes=len(counts),unmapped=unmapped,identities=identity_rows,first_MSword_never_reconstructed=True,only_scalar_counts_not_new_STA_text=True,word_tokenization_unchanged=True)
    baseline=dict(rows=base_rows,features=basefeatures,flags=flags)
    if unmapped:return dict(receipt=receipt,baseline=baseline,ready=None)
    ready={}
    for condition in ('JOINT','STA_ONLY'):
        lengths=[(len(w),counts[w]) if condition=='JOINT' else counts[w] for w in words];features=[f|dict(length=L) for f,L in zip(basefeatures,lengths,strict=True)];rows=[r|dict(lengths=[lengths[i] for i in r['states']]) for r in base_rows];support=core.support(rows,flags,audit);support.update(lines=len(rows),groups=receipt['groups'],tail_words=receipt['tail_words'],word_types=len(words));support['passes']=support['opportunities']>=100 and support['opportunity_groups']>=15 and support['mobile_lines']>=30 and support['mobile_groups']>=10;ready[condition]=dict(rows=rows,features=features,flags=flags,support=support)
    return dict(receipt=receipt,baseline=baseline,ready=ready)


def analyze_data(prepared,audit,budget,checkpoint):
    receipts={v:d['receipt'] for v,d in prepared.items()};common=dict(projection_receipts=receipts,analysis_role='validation',exposure='PREVIOUSLY_EVALUATED_VAL_NOT_TRAIN_OR_PRISTINE',deterministic_count_from_authorised_EVA_spelling=True,no_STA_transcription_or_source_read=True,no_new_word_boundaries=True)
    if any(d['ready'] is None for d in prepared.values()):return common|dict(outcome='UNASSESSABLE_GROUPING_COVERAGE')
    ready={c:{v:d['ready'][c] for v,d in prepared.items()} for c in ('JOINT','STA_ONLY')};support={c:{v:f['support'] for v,f in vs.items()} for c,vs in ready.items()};checkpoint(dict(stage='COVERAGE_AND_SUPPORT',support=support));common['support']=support
    if not all(s['passes'] for s in support['JOINT'].values()):return common|dict(outcome='UNASSESSABLE_TRANSPORT_JOINT_LENGTH_SUPPORT')
    assert all(s['passes'] for s in support['STA_ONLY'].values());baselines={}
    for v,d in prepared.items():
        frame=d['baseline'];rows=frame['rows'];flags=frame['flags'];actual=core.groups(rows,[r['states'] for r in rows],flags,audit);expected=defaultdict(lambda:[Fraction() for _ in range(3)])
        for row in rows:
            values=core.expected(row,flags,audit)
            for j,x in enumerate(values):expected[row['group']][j]+=x
        oldmean=fsum(1000*float(Fraction(xs[2])-expected[g][2])/xs[3] for g,xs in sorted(actual.items()))/len(actual);baselines[v]=dict(actual=actual,expected=expected,mean=oldmean)
    results={c:score_condition(vs,audit,budget,lambda r:checkpoint(r|dict(condition=c))) for c,vs in ready.items()};comparisons={}
    for vi,(v,baseline) in enumerate(baselines.items()):
        actual=baseline['actual'];indices=results['JOINT']['views'][v]['delta_bootstrap']['indices'];assert indices==results['STA_ONLY']['views'][v]['delta_bootstrap']['indices'];comparisons[v]={}
        for condition,out in results.items():
            new=out['views'][v];assert new['observed_groups']==actual;rows=[dict(group=g,glyphs=xs[3],gain_bits=float(1000*(baseline['expected'][g][2]-Fraction(new['expected_groups'][g][2])))) for g,xs in sorted(actual.items())];sampler=base.reference_bootstrap if audit else base.bootstrap;contrast=sampler(rows,1570000+10000*vi);assert contrast['indices']==indices and abs(contrast['summary']['mean']-(new['delta_bootstrap']['summary']['mean']-baseline['mean']))<1e-10;comparisons[v][condition+'_minus_EVA_reference']=contrast
    primary=results['JOINT']['outcome'];outcome={'CONDITIONAL_BODY_ORDER_EXCESS':'TRANSPORTED_17GROUP_JOINT_LENGTH_BODY_ORDER_EXCESS','CONDITIONAL_BODY_ORDER_REVERSE':'TRANSPORTED_17GROUP_JOINT_LENGTH_BODY_ORDER_REVERSE','SMALL_BODY_RESIDUAL':'SMALL_TRANSPORT_JOINT_LENGTH_RESIDUAL','UNRESOLVED':'UNRESOLVED_TRANSPORT_JOINT_LENGTH'}[primary]
    return common|dict(outcome=outcome,conditions=results,paired_reference_change_diagnostics=comparisons,EVA_baseline_points={v:d['mean'] for v,d in baselines.items()},STA_ONLY_secondary_never_primary=True,original_observed_groups_identical=True)


def evaluate(read,grant,audit,budget,checkpoint):
    bundle=json.loads(read(MODEL));assert bundle['format']=='frozen-canonical-group-count-rules-v1' and bundle['source_mapping_snapshot_sha256']==rules.SNAPSHOT_SHA and bundle['no_query_fit'] and bundle['no_protected_source'] and bundle['word_tokenization_unchanged'];models=rules.compile_snapshot(bundle['maps']);split=base.load('data/metadata/folio_split.json');parser=scope.transport.oracle.project if audit else scope.transport.production.project;prepared={}
    for v in base.VIEWS:
        parsed=parser(io.BytesIO(read(scope.val_path(v))),grant,split,base.ALPHABET);assert {r['group'] for r in parsed}==set(grant['groups']);d=prepare(parsed,v.split('_')[0],bundle,models,audit);s=d['receipt'];assert (s['lines'],s['tail_words'],s['EVA_codepoints'])==EXPECTED[v] and s['groups']==17;prepared[v]=d;budget();checkpoint(dict(stage='SOURCE_COHORT_PROJECTED',view=v,lines=s['lines'],words=s['tail_words'],unmapped_wordtypes=len(s['unmapped'])))
    return analyze_data(prepared,audit,budget,checkpoint)


def qualify(path):
    grant=base.load(GRANT);reg={k:grant[k] for k in ('sources','groups','pages')}|dict(passes_per_file=dict(producer=1,auditor=1));auth=reg|dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True);scope.check_scope(reg,grant,auth)
    for changed in (reg|dict(groups=grant['groups']+['f57']),reg|dict(sources=grant['sources']|{'results/E1111/v1/ZL_STA/occurrences.jsonl.gz':'0'*64}),reg|dict(passes_per_file=dict(producer=2,auditor=1))):
        try:scope.check_scope(changed,grant,auth)
        except AssertionError:pass
        else:raise AssertionError('expanded scope accepted')
    rs=[dict(code=c,spelling=w,source_line=i+5) for i,(c,w) in enumerate((('A1','a'),('Q1','q'),('Y1','y'),('K1','aa')))];snapshot={s:dict(input_alphabet=info[0],target='STA1 detailed',scoped_rules=rs) for s,info in rules.projection.SOURCE_INFO.items()};bundle=dict(maps=snapshot);models=rules.compile_snapshot(snapshot);toygrant=dict(groups=['ownedval'],pages=['f8r']);split={'ownedval':dict(split='validation',pages=['f8r'])};entries=[]
    for line,ws in enumerate((('aa','ay','qaa','aaa','ay','qy','aa'),('q','qa','qaa','qy'))):
        for j,w in enumerate(ws,1):entries.append(dict(source_index=line,locus=f'f8r.{line+1}',index=j,page='f8r',group='ownedval',base=list(w[1:] if w.startswith('q') else w),role='UNUSED',q=w.startswith('q'),y='UNUSED',excluded=not bool(w[1:] if w.startswith('q') else w),analysis_role='validation'))
    raw=b''.join((json.dumps(r,separators=(',',':'))+'\n').encode() for r in entries);parsers=(scope.transport.production.project,scope.transport.oracle.project);parsed=[p(io.BytesIO(raw),toygrant,split,base.ALPHABET) for p in parsers];assert parsed[0]==parsed[1];bad=raw.replace(b'"ownedval"',b'"outside"',1).replace(b'"base":["a","a"]',b'"base":INVALID',1)
    for parser in parsers:
        try:parser(io.BytesIO(bad),toygrant,split,base.ALPHABET)
        except (ValueError,AssertionError) as e:assert not isinstance(e,json.JSONDecodeError)
        else:raise AssertionError('spelling before scope')
    outputs=[]
    for audit in (False,True):
        prepared={v:prepare(parsed[audit],v.split('_')[0],bundle,models,audit) for v in base.VIEWS};assert all(d['receipt']['tail_words']==11 and not d['receipt']['unmapped'] for d in prepared.values());assert analyze_data(prepared,audit,lambda:None,lambda r:None)['outcome']=='UNASSESSABLE_TRANSPORT_JOINT_LENGTH_SUPPORT'
        for d in prepared.values():
            for frame in d['ready'].values():frame['support']['passes']=True
        outputs.append(json.loads(encode(analyze_data(prepared,audit,lambda:None,lambda r:None))))
        unsupported=copy.deepcopy(parsed[audit]);letter=next(c for c in base.ALPHABET if c not in 'aqy');ws=unsupported[0]['tail'].split(' ');ws[0]=letter;unsupported[0]['tail']=' '.join(ws);unsupported[0]['observed_glyphs']=sum(map(len,ws));badprepared={v:prepare(unsupported,v.split('_')[0],bundle,models,audit) for v in base.VIEWS};assert analyze_data(badprepared,audit,lambda:None,lambda r:None)['outcome']=='UNASSESSABLE_GROUPING_COVERAGE'
    maximum=lifecycle.comparelib.strict_compare(*outputs);out=path+'/finalizer_control';lifecycle.finalize(outputs[0],False,'0'*40,out,[],0.,0);assert lifecycle.finalize(outputs[1],True,'0'*40,out,[],0.,0)['status']=='AUDIT_PASS'
    return dict(status='PASS',source_payload_reads=0,exact_standing_scope_and_excluded_STA_source_refused=True,identity_prefix_before_spelling=True,independent_parsers_and_group_encoders=True,q_only_word_and_original_indices_preserved=True,unmapped_coverage_before_all_effects=True,primary_support_and_secondary_no_rescue=True,word_boundaries_unchanged_and_no_new_STA_text=True,paired_indices_and_actual_finalizer_paths=True,maximum_owned_delta=maximum)


def main():
    if '--owned' in sys.argv:
        path='results/E1570/VAL_qualification/'+str(time.time_ns());base.write(path+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1570.py')))
        try:t=time.monotonic();r=qualify(path)|dict(seconds=time.monotonic()-t);base.write(path+'/complete.json',r);print(json.dumps(r|dict(receipt=path+'/complete.json')));return
        except BaseException as e:base.write(path+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    reg=base.load(REG);auth=base.load(AUTH);grant=base.load(GRANT);scope.check_scope(reg,grant,auth);assert auth['registration_sha256']==base.sha(REG) and auth['standing_grant_sha256']==base.sha(GRANT) and auth['question_item_id']==grant['question_item_id'] and auth['code_sha256']==base.sha('tools/E1570.py') and reg['models']==MODELS;assert all(base.sha(p)==h for p,h in reg['bindings'].items()) and base.load(reg['qualification'])['status']=='PASS' and base.load('data/metadata/E1570_rule_closure.json')['audit']=='EXACT_PASS';audit='--audit' in sys.argv;phase='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,'tools/E1570.py','tools/E1570_rules.py','tools/E1504_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    allowed=MODELS[phase]|grant['sources'];base.write(OUT+f'/{phase}_started.json',dict(freeze_commit=freeze,sources=allowed,protected_inputscope='SAME_TWO_EVA_LEDGERS_ONLY',no_STA_transcription_read=True));start=time.monotonic();peak=0;consumed=[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<150,'TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(p):
                budget();assert p in allowed and p not in consumed;consumed.append(p);journal.write(json.dumps(dict(path=p,sha256=allowed[p],source_role='UNPROTECTED_FROZEN_RULE_PARAMETERS' if p==MODEL else 'AUTHORISED_EVA_VAL'))+'\n');journal.flush()
                if p.endswith('.gz'):return archive.read_once(p,allowed[p],cap=64*1024**2)
                raw=(ROOT/p).read_bytes();assert len(raw)<4*1024**2 and sha256(raw).hexdigest()==allowed[p];return raw
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,grant,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();print(json.dumps(lifecycle.finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as e:base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True,no_native_retry=True));raise


if __name__=='__main__':main()
