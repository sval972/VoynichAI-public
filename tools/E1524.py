"""Parameter-free current beyond exactperline facing-y/q count."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1513 as provenance
from tools import E1524_math as core
from tools.E1519_cost import working_set
from tools.E1520 import compare
old=core.old;base,archive,encode=provenance.base,provenance.archive,provenance.encode
OUT='results/E1524';REG='data/metadata/E1524_registration.json';PROTOCOL='experiments/E1524_FACING_COUNT_CURRENT_PROTOCOL.md'


def source(ph):return f'results/E1504/{ph}.json.gz'


def score(Cs,Js):return sum((F(1000*Cs[g],Js[g]) for g in sorted(Js)),F())/len(Js)


def ranks(observed,refs):return F(1+sum(x>=observed for x in refs),len(refs)+1),F(1+sum(x<=observed for x in refs),len(refs)+1)


def prepare(view,split,folds,audit,budget,polybudget,checkpoint):
    features=view['features'];flags=[f['flags'] for f in features];rows=view['rows'];expected=view['expected_rows'];assert len(rows)==len(expected) and all(type(f['flags']) is int and 0<=f['flags']<4 and type(f['length']) is int and f['length']>0 for f in features);seen=set();loci=set();records=[];jobs=[];variable=0;groups=set();states=0
    for ordinal,(row,ex) in enumerate(zip(rows,expected,strict=True)):
        budget();assert row['source_index'] not in seen and row['locus'] not in loci;seen.add(row['source_index']);loci.add(row['locus']);assert split[row['group']]['split']=='train' and row['page'] in split[row['group']]['pages'] and row['fold']==folds[row['group']]
        assert 2<=len(row['states'])<=63 and all(type(w) is int and 0<=w<len(features) for w in row['states']) and row['lengths']==[features[w]['length'] for w in row['states']]
        graph=old.Graph(row,flags,audit,budget=budget);polybudget.graph(graph.states);ref=core.Reference(graph,audit,polybudget);states+=graph.states;assert ref.unconditional_expected==F(ex[2]);current=old.uniform.parts(row['states'],flags,audit)[2]
        if ref.variance>0:variable+=1;groups.add(row['group'])
        r={k:row[k] for k in ('source_index','locus','page','group','fold','tail_digest')};r.update(words=len(row['states']),junctions=len(row['states'])-1,actual_facing_count=ref.actual_J,observed_current=current,conditional_expected_exact=str(ref.expected),conditional_variance_exact=str(ref.variance),conditional_flag_paths=str(ref.count),all_flag_paths=str(ref.flagpaths),wholeword_lift=str(ref.word_lift),unconditional_expected_exact=str(ref.unconditional_expected),polynomial=[list(map(str,[j,*values])) for j,values in sorted(ref.polynomial.items())],graph=dict(states=graph.states,hash=graph.hash,unique_assignments=str(graph.unique_assignments)));records.append(r);jobs.append((row,ref));checkpoint(dict(stage='ROW_CONDITIONAL_READY',row=r))
    return dict(records=records,features=features,support=dict(lines=len(rows),tail_words=sum(len(r['states']) for r in rows),all_groups=len({r['group'] for r in rows}),conditional_variable_lines=variable,conditional_variable_groups=sorted(groups),summed_graph_states=states,passes=variable>=30 and len(groups)>=10)),jobs


def analyze(prepared,audit,seed,budget,checkpoint,replicas=199):
    data,jobs=prepared;Cs=defaultdict(int);Es=defaultdict(F);Js=defaultdict(int);refs=[defaultdict(int) for _ in range(replicas)];hashes=[sha256() for _ in range(replicas)]
    for ordinal,((row,reference),record) in enumerate(zip(jobs,data['records'],strict=True)):
        budget();g=row['group'];Cs[g]+=record['observed_current'];Es[g]+=reference.expected;Js[g]+=record['junctions'];currents=[]
        for draw in range(replicas):
            out=reference.draw(seed+1000+1000*ordinal+draw);assert [data['features'][w]['length'] for w in out]==row['lengths'];C=old.uniform.parts(out,reference.g.flags,audit)[2];refs[draw][g]+=C;currents.append(C);hashes[draw].update(encode([row['source_index'],out]))
        record['reference_currents']=currents;checkpoint(dict(stage='ROW_REFERENCES_COMPLETE',source_index=row['source_index'],group=g,draws=replicas,reference_currents=currents))
    observed=score(Cs,Js);expected=score(Es,Js);residual=observed-expected;refstats=[score(r,Js) for r in refs];upper,lower=ranks(observed,refstats);group_rates={g:F(1000)*(Cs[g]-Es[g])/Js[g] for g in Js};sampler=base.reference_bootstrap if audit else base.bootstrap;bootstrap=sampler([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in sorted(group_rates.items())],seed);assert abs(bootstrap['summary']['mean']-float(residual))<1e-9
    return data|dict(observed_exact=str(observed),observed=float(observed),expected_exact=str(expected),expected=float(expected),residual_exact=str(residual),residual=float(residual),group_currents=dict(Cs),group_expected_exact={g:str(x) for g,x in Es.items()},group_junctions=dict(Js),group_residual_rates_exact={g:str(x) for g,x in group_rates.items()},reference_statistics_exact=list(map(str,refstats)),reference_group_currents=[dict(r) for r in refs],reference_hashes=[h.hexdigest() for h in hashes],upper_exact=str(upper),lower_exact=str(lower),bootstrap=bootstrap)


def decision(views):
    if all(F(d['residual_exact'])>5 and d['bootstrap']['summary']['low']>0 and F(d['upper_exact'])<=F(1,100) for d in views.values()):return 'FACING_COUNT_ORIENTATION_EXCESS'
    if all(F(d['residual_exact'])<-5 and d['bootstrap']['summary']['high']<0 and F(d['lower_exact'])<=F(1,100) for d in views.values()):return 'FACING_COUNT_ORIENTATION_DEFICIT'
    if all(d['bootstrap']['summary']['low']>=-5 and d['bootstrap']['summary']['high']<=5 for d in views.values()):return 'SMALL_CONDITIONAL_CURRENT_RESIDUAL'
    return 'UNRESOLVED'


def evaluate(saved,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];polys=core.Budget(budget);prepared={};total=0
    try:
        for v in base.VIEWS:
            prepared[v]=prepare(saved['views'][v],split,folds,audit,budget,polys,lambda row:checkpoint(row|dict(view=v)));total+=prepared[v][0]['support']['summed_graph_states']
            if total>2000000:raise core.Limit('TOTAL_GRAPH_STATE_CAP')
    except (core.Limit,old.StateCap) as e:return dict(outcome='UNASSESSABLE_PARTITION_LIMIT',reason=str(e),prepared_views={v:d[0] for v,d in prepared.items()},all_source_identities={v:[{k:r[k] for k in ('source_index','locus','page','group','fold')} for r in d['rows']] for v,d in saved['views'].items()})
    assert [(d[0]['support']['lines'],d[0]['support']['tail_words'],d[0]['support']['all_groups']) for d in prepared.values()]==[(682,5000,43),(1575,12676,45)]
    if not all(d[0]['support']['passes'] for d in prepared.values()):return dict(outcome='UNASSESSABLE_CONDITIONAL_SUPPORT',views={v:d[0] for v,d in prepared.items()})
    views={v:analyze(d,audit,1524000+10000000*i,budget,lambda row:checkpoint(row|dict(view=v))) for i,(v,d) in enumerate(prepared.items())};return dict(outcome=decision(views),views=views)


def selfcheck(audit):
    checks=core.selfcheck(audit);assert score({'a':1,'b':-1},{'a':2,'b':4})==125 and ranks(F(1),[F(1),F(0),F(2)])==(F(3,4),F(3,4))
    flags=[0,1,2,3,0];features=[dict(flags=s,length=2,word_digest=sha256(str(i).encode()).hexdigest()) for i,s in enumerate(flags)];rows=[dict(source_index=i,locus=f'owned{i}.1',page=f'owned{i}',group=f'owned{i}',fold=i,tail_digest='0'*64,states=[0,1,2,3,0,2,3],lengths=[2]*7) for i in range(3)];view=dict(rows=rows,features=features,expected_rows=[list(map(str,old.uniform.expected(r,flags,audit))) for r in rows]);split={r['group']:dict(split='train',pages=[r['page']]) for r in rows};folds={r['group']:r['fold'] for r in rows};outputs=[]
    for a in (False,True):d=prepare(view,split,folds,a,lambda:None,core.Budget(),lambda x:None);outputs.append(analyze(d,a,1524000,lambda:None,lambda x:None,replicas=7))
    assert compare(outputs[0],outputs[1])[0]<1e-8;compare(outputs[0],json.loads(encode(outputs[0])))
    poisoned={g:x|dict(split='validation') for g,x in split.items()}
    try:prepare(view,poisoned,folds,audit,lambda:None,core.Budget(),lambda x:None)
    except AssertionError:pass
    else:raise AssertionError('protected role accepted')
    for direction,outcome in [(1,'FACING_COUNT_ORIENTATION_EXCESS'),(-1,'FACING_COUNT_ORIENTATION_DEFICIT')]:
        x=dict(residual_exact=str(6*direction),upper_exact='1/200' if direction==1 else '1',lower_exact='1/200' if direction==-1 else '1',bootstrap=dict(summary=dict(low=1 if direction==1 else -8,high=8 if direction==1 else -1)));assert decision({'a':x,'b':x})==outcome
    return checks|dict(actual_junction_group_weights=True,exact_rank_ties=True,owned_full_reference_bootstrap_replay=True,json_identity_roundtrip=True,protected_role_refused=True,joint_decision_directions=True)


def main(audit,preflight):
    checks=selfcheck(audit)
    if preflight:print(json.dumps(checks,sort_keys=True));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);path=source(ph);allowed={path:provenance.GEOMETRY[ph]};assert reg['sources'][ph]==allowed and reg['scientific_checks']==checks and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1524.py','tools/E1524_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<600,'TIME_CAP';size=working_set();peak=max(peak,size);assert size<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            budget();journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();saved=json.loads(archive.read_once(path,allowed[path],cap=8*1024**2))
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<32*1024**2
            result=evaluate(saved,audit,budget,checkpoint)
        budget();maximum=None
        if audit:
            p=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={p:base.sha(p)};maximum=compare(result,base.readgz(p))
        assert len(encode(result))<64*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=[path],outputs={output:base.sha(output)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
