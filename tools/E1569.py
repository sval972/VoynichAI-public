"""Body placement conditional on BOTH EVA and canonical grouped-unit lengths."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations,product
from math import fsum
from pathlib import Path
import copy,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1504 as observation,E1566 as lifecycle,E1491 as comparelib,E1569_projection as projection
from tools.E1519_cost import working_set
base,archive,encode,core=observation.base,observation.archive,observation.encode,observation.core
OUT='results/E1569';REG='data/metadata/E1569_registration.json';PROTOCOL='experiments/E1569_JOINT_LENGTH_BODY_ORDER_PROTOCOL.md';CONVERTED='results/E008/v1/converted_loci.jsonl.gz';CONVERTED_SHA='b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8'
SOURCES={'producer':{'results/E1504/producer.json.gz':'a53e78e0ac2555ac21fd8c67f484cafe2f6b63617d7c756acfc2976e6a7d0de4',CONVERTED:CONVERTED_SHA},'auditor':{'results/E1504/auditor.json.gz':'35669f09db17fb6e8ba3af6de14d651e60c826009bd94c71920c08741942a53e',CONVERTED:CONVERTED_SHA}}
NAMES=projection.NAMES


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
        sampler=base.reference_bootstrap if audit else base.bootstrap;bootstrap=sampler(data,1569000+10000*vi);references=[]
        for draw in range(199):
            budget();seed=1569000+10000*vi+draw;states=core.draw(rows,seed,audit)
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


def analyze_data(data,originals,audit,budget,checkpoint):
    supports={c:{v:f['support'] for v,f in vs.items()} for c,vs in data['ready'].items()};checkpoint(dict(stage='EXACT_MATCH_AND_PRIMARY_SUPPORT',support=supports))
    common=dict(source_matching=data['certificates'],converted_policy_rows=data['converted_policy_rows'],converted_total_rows=data['converted_total_rows'],strict_rows=data['strict_rows'],support=supports,originals_unchanged=True,actual_MSword1_unused_for_scored_features=True,no_new_UNIT_generator_or_physical_truth=True)
    if not all(s['passes'] for s in supports['JOINT'].values()):return common|dict(outcome='UNASSESSABLE_JOINT_LENGTH_SUPPORT')
    for v in NAMES:
        for field in ('opportunities','opportunity_groups','mobile_lines','mobile_groups'):assert supports['STA_ONLY'][v][field]>=supports['JOINT'][v][field]
        assert supports['STA_ONLY'][v]['passes']
    results={c:score_condition(vs,audit,budget,lambda r:checkpoint(r|dict(condition=c))) for c,vs in data['ready'].items()};comparisons={}
    for vi,v in enumerate(NAMES):
        baseline=originals[v];actual=baseline['observed_groups'];indices=results['JOINT']['views'][v]['delta_bootstrap']['indices'];assert indices==results['STA_ONLY']['views'][v]['delta_bootstrap']['indices'];oldE=defaultdict(lambda:[Fraction() for _ in range(3)])
        for row,values in zip(baseline['rows'],baseline['expected_rows'],strict=True):
            for j,x in enumerate(values):oldE[row['group']][j]+=Fraction(x)
        comparisons[v]={}
        for condition,out in results.items():
            new=out['views'][v];assert new['observed_groups']==actual;rows=[]
            for g,xs in sorted(actual.items()):
                numerator=1000*(oldE[g][2]-Fraction(new['expected_groups'][g][2]));rows.append(dict(group=g,glyphs=xs[3],gain_bits=float(numerator)))
            sampler=base.reference_bootstrap if audit else base.bootstrap;contrast=sampler(rows,1569000+10000*vi);assert contrast['indices']==indices;assert abs(contrast['summary']['mean']-(new['delta_bootstrap']['summary']['mean']-baseline['delta_bootstrap']['summary']['mean']))<1e-10;comparisons[v][condition+'_minus_original_EVA']=contrast
    primary=results['JOINT']['outcome'];outcome={'CONDITIONAL_BODY_ORDER_EXCESS':'JOINT_LENGTH_BODY_ORDER_EXCESS','CONDITIONAL_BODY_ORDER_REVERSE':'JOINT_LENGTH_BODY_ORDER_REVERSE','SMALL_BODY_RESIDUAL':'SMALL_JOINT_LENGTH_RESIDUAL','UNRESOLVED':'UNRESOLVED_JOINT_LENGTH'}[primary]
    return common|dict(outcome=outcome,conditions=results,paired_reference_change_diagnostics=comparisons,STA_ONLY_secondary_never_primary=True,observed_currents_and_all_word_bags_identical=True)


def evaluate(old,converted,split,folds,audit,budget,checkpoint):
    assert set(old['views'])==set(NAMES) and old['outcome']=='BODY_ORDER_EXCESS';data=projection.build(old['views'],converted,split,folds,audit,budget);return analyze_data(data,old['views'],audit,budget,checkpoint)


def toy_inputs():
    tokens=['x','aa','ay','qaa','aaa','ee','qy','ad'];words=sorted(set(tokens[1:]));index={w:i for i,w in enumerate(words)};features=[dict(word_digest=sha256(w.encode()).hexdigest(),length=len(w),flags=int(w.startswith('q'))+2*int(w.endswith('y'))) for w in words];flags=[f['flags'] for f in features];row=dict(source_index=0,locus='f8r.1',page='f8r',group='f8',fold=0,states=[index[w] for w in tokens[1:]],lengths=list(map(len,tokens[1:])),tail_digest=sha256(encode(tokens[1:])).hexdigest());expected=list(map(str,core.expected(row,flags,False)));actual=core.groups([row],[row['states']],flags,False);oldmean=1000*(Fraction(actual['f8'][2])-Fraction(expected[2]))/actual['f8'][3];view=dict(rows=[row],features=features,expected_rows=[expected],observed_groups=actual,delta_bootstrap=dict(summary=dict(mean=float(oldmean))));records=[]
    for source,(alphabet,h) in projection.SOURCE_INFO.items():
        uu=[];sp=[]
        for word in tokens:
            codes=[];spans=[];i=0
            while i<len(word):
                if word[i:i+2]=='aa':code,width='K1',2
                elif word[i:i+2]=='ee':code,width='K2',2
                else:code,width=word[i].upper()+'1',1
                codes.append(code);spans.append(dict(start=i,end=i+width,code=code,rule_line=5));i+=width
            uu.append(codes);sp.append(spans)
        records.append(dict(view=source+'|strict-v1',source=source,source_sha256=h,alphabet=alphabet,split='train',locus_id='f8r.1',folio_group='f8',fold=0,source_line_start=3,source_line_end=3,tokens=tokens,units=uu,spans=sp,span_coordinates='policy-normalized token codepoint offsets'))
    return {n:copy.deepcopy(view) for n in NAMES},records


def exact_tuple_check():
    cases=0
    for n in (2,4,6):
        flags=[0,2,3,0,1,2][:n];row=dict(source_index=0,group='owned',states=list(range(n)),lengths=[(2,1 if i%2 else 2) for i in range(n)]);pools=core.body_pools(row);choices=[list(permutations(xs)) for xs in pools.values()];values=[]
        for assignments in product(*choices):
            states=row['states'][:]
            for positions,perm in zip(pools.values(),assignments,strict=True):
                for p,i in zip(positions,perm,strict=True):states[p]=row['states'][i]
            values.append(core.parts(states,flags,False)[2])
        expected=Fraction(sum(values),len(values));assert core.expected(row,flags,False)[2]==core.expected(row,flags,True)[2]==expected
        for seed in range(3):
            draw=core.draw([row],seed,False);assert draw==core.draw([row],seed,True);assert [row['lengths'][i] for i in draw[0]]==row['lengths'] and Counter(draw[0])==Counter(row['states'])
        cases+=1
    return cases


def qualify(path):
    originals,records=toy_inputs();split={'f8':dict(split='train',pages=['f8r'])};folds={'f8':0};raw=lambda rs:b''.join((json.dumps(r)+'\n').encode() for r in rs);outputs=[]
    for audit in (False,True):
        data=projection.build(originals,raw(records),split,folds,audit,lambda:None,False);assert data['strict_rows']==2 and all(d['support']['tail_words']==7 for d in data['ready']['JOINT'].values());assert analyze_data(data,originals,audit,lambda:None,lambda r:None)['outcome']=='UNASSESSABLE_JOINT_LENGTH_SUPPORT'
        for frames in data['ready'].values():
            for frame in frames.values():frame['support']['passes']=True
        outputs.append(json.loads(encode(analyze_data(data,originals,audit,lambda:None,lambda r:None))))
        for kind in ('role','span','code','word','missing','source'):
            rs=copy.deepcopy(records)
            if kind=='role':rs[0]['split']='validation'
            elif kind=='span':rs[0]['spans'][1][0]['start']=1
            elif kind=='code':rs[0]['units'][1][0]='invalid'
            elif kind=='word':rs[0]['tokens'][1]='az'
            elif kind=='missing':rs=rs[1:]
            else:rs[0]['source_sha256']='0'*64
            try:projection.build(originals,raw(rs),split,folds,audit,lambda:None,False)
            except (AssertionError,KeyError):pass
            else:raise AssertionError('invalid conversion accepted '+kind)
    maximum=comparelib.strict_compare(*outputs);out=path+'/finalizer_control';lifecycle.finalize(outputs[0],False,'0'*40,out,[],0.,0);assert lifecycle.finalize(outputs[1],True,'0'*40,out,[],0.,0)['status']=='AUDIT_PASS';cases=exact_tuple_check()
    return dict(status='PASS',source_payload_reads=0,strict_source_identity_and_wordhash_matching=True,canonical_units_spans_code_role_source_guards=True,first_MSword_omitted_and_original_tail_preserved=True,tuplekey_exact_orbit_cases=cases,tuplekey_bag_and_vector_preservation=True,primary_support_before_any_effects=True,paired_indices_and_two_condition_owned199cohorts=True,actual_finalizer_paths_exercised=True,maximum_owned_delta=maximum)


def main():
    if '--owned' in sys.argv:
        path=OUT+'/qualification/'+str(time.time_ns());base.write(path+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1569.py'),projection_sha256=base.sha('tools/E1569_projection.py')))
        try:t=time.monotonic();r=qualify(path)|dict(seconds=time.monotonic()-t);base.write(path+'/complete.json',r);print(json.dumps(r|dict(receipt=path+'/complete.json')));return
        except BaseException as e:base.write(path+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items()) and base.load(reg['qualification'])['status']=='PASS';audit='--audit' in sys.argv;ph='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1569.py','tools/E1569_projection.py','tools/E1504_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph],primary='JOINT_EVA_STA_LENGTH',secondary='STA_ONLY'));start=time.monotonic();peak=0;consumed=[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180,'TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'MEMORY_CAP'
    try:
        saved=[]
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            for p,h in SOURCES[ph].items():budget();consumed.append(p);journal.write(json.dumps(dict(path=p,sha256=h))+'\n');journal.flush();saved.append(archive.read_once(p,h,cap=64*1024**2))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(json.loads(saved[0]),saved[1],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();print(json.dumps(lifecycle.finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True,no_native_retry=True));raise


if __name__=='__main__':main()
