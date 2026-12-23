"""Parameter-free literal adjacency beyond full fine endpoint layout."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
import json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
from tools import E1510_math as core
base,archive,encode=prior.base,prior.archive,prior.encode
OUT='results/E1510';REG='data/metadata/E1510_registration.json';PROTOCOL='experiments/E1510_FINE_GIVEN_IDENTITY_ADJACENCY_PROTOCOL.md'
FRAMES={'ZL_EVA':'5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c','IT_EVA':'420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b'}
def sources():return {f'results/E1165/v1/{v}/frame.json.gz':h for v,h in FRAMES.items()}


def prepare(frame,split,folds,audit):
    base.validate_frame(frame,split,folds,base.ALPHABET);words=sorted({w for r in frame for w in r['line'].split()[1:]});index={w:i for i,w in enumerate(words)};features=[[len(w),w[0],w[-1]] for w in words];rows=[];mobile=[]
    for r in sorted(frame,key=lambda r:r['source_index']):
        ws=r['line'].split()[1:];row={k:r[k] for k in ('source_index','locus','page','group','fold')};row.update(states=[index[w] for w in ws],word_digest=sha256(encode(ws)).hexdigest());witness=core.mobility(row,features)
        row.update(mobility_witness=witness,expected_exact=str(core.expected(row,features,audit)),observed=core.statistic(row['states']));rows.append(row)
        if witness:mobile.append(row)
    support=dict(lines=len(rows),tail_words=sum(len(r['states']) for r in rows),groups=len({r['group'] for r in rows}),mobile_lines=len(mobile),mobile_groups=len({r['group'] for r in mobile}))
    support['passes']=support['mobile_lines']>=25 and support['mobile_groups']>=20
    return dict(rows=rows,features=features,vocabulary=[dict(word_digest=sha256(w.encode()).hexdigest(),length=f[0],first=f[1],last=f[2]) for w,f in zip(words,features,strict=True)],support=support)


def view(d,audit,seed,budget,checkpoint):
    rows=d['rows'];actual=core.groups(rows,[r['states'] for r in rows]);expected=defaultdict(Fraction)
    for r in rows:expected[r['group']]+=Fraction(r['expected_exact'])
    exact={g:[expected[g],v[1],v[2]] for g,v in actual.items()};observed_rate=core.rate(actual);expected_rate=core.rate(exact);delta=observed_rate-expected_rate
    records=[dict(group=g,glyphs=1,gain_bits=float(Fraction(1000,actual[g][1])*(actual[g][0]-expected[g]))) for g in sorted(actual)]
    bootstrap=(base.reference_bootstrap if audit else base.bootstrap)(records,seed);cohorts=[]
    for draw in range(199):
        budget();states=core.draw(rows,d['features'],seed+1000+draw,audit);gs=core.groups(rows,states);assert all(gs[g][1:]==actual[g][1:] for g in actual)
        h=sha256()
        for row,ws in zip(rows,states,strict=True):h.update(encode([row['source_index'],ws]))
        r=core.rate(gs);record=dict(draw=draw,seed=seed+1000+draw,groups=gs,rate_exact=str(r),rate=float(r),hash=h.hexdigest());cohorts.append(record);checkpoint(dict(status='COHORT_COMPLETE',**record))
    higher=sum(Fraction(c['rate_exact'])>=observed_rate for c in cohorts);lower=sum(Fraction(c['rate_exact'])<=observed_rate for c in cohorts)
    return d|dict(observed_groups=actual,expected_groups={g:str(x) for g,x in expected.items()},observed_rate=float(observed_rate),expected_rate=float(expected_rate),delta=float(delta),delta_exact=str(delta),delta_bootstrap=bootstrap,
                  references=cohorts,reference_higher_equal=higher,reference_lower_equal=lower,upper_rank_fraction=(higher+1)/200)


def evaluate(read,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={v:prepare(read(f'results/E1165/v1/{v}/frame.json.gz'),split,folds,audit) for v in base.VIEWS}
    assert sum(d['support']['lines'] for d in ready.values())==2257 and sum(d['support']['tail_words'] for d in ready.values())==17676
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',views=ready)
    views={v:view(d,audit,1510000+10000*i,budget,lambda r:checkpoint(dict(view=v,**r))) for i,(v,d) in enumerate(ready.items())}
    excess=all(d['delta']>1 and d['delta_bootstrap']['summary']['low']>0 and d['reference_higher_equal']==0 for d in views.values());deficit=all(d['delta']< -1 and d['delta_bootstrap']['summary']['high']<0 and d['reference_lower_equal']==0 for d in views.values());small=all(d['delta_bootstrap']['summary']['low']>=-1 and d['delta_bootstrap']['summary']['high']<=1 for d in views.values())
    return dict(outcome='IDENTITY_ADJACENCY_EXCESS' if excess else 'IDENTITY_ADJACENCY_DEFICIT' if deficit else 'SMALL_IDENTITY_RESIDUAL' if small else 'UNRESOLVED',views=views)


def selfcheck(audit):
    checks=core.selfcheck();frame=[dict(source_index=0,locus='f8r.1',page='f8r',group='owned',fold=0,line='o bb aaa aaa aba bb',K=6,glyphs=14)];split={'owned':dict(split='train',pages=['f8r'])};folds={'owned':0}
    d=prepare(frame,split,folds,audit);assert d['support']['mobile_lines']==1 and not d['support']['passes'] and d['rows'][0]['expected_exact']=='2/3'
    owned=view(d,audit,1510000,lambda:None,lambda r:None);prior.strict_compare(owned,json.loads(encode(owned)))
    assert owned['delta']>0
    try:prepare([frame[0]|dict(analysis_role='val')],split,folds,audit)
    except AssertionError:pass
    else:raise AssertionError('protected role accepted')
    return checks|dict(actual_first_word_hidden=True,support_gate=True,protected_role_refused=True,owned_result_archive_roundtrip=True)


def main(audit,preflight):
    checks=selfcheck(audit)
    if preflight:print(json.dumps(checks));return
    reg=base.load(REG);ph='auditor' if audit else 'producer';allowed=sources();assert reg['sources'][ph]==allowed and checks==reg['scientific_checks'] and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1510.py','tools/E1510_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<120,'TIME_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                assert path in allowed and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();budget();return json.loads(archive.read_once(path,allowed[path],cap=4*1024**2))
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')};maximum=prior.strict_compare(result,base.readgz(OUT+'/producer.json.gz'))
        assert len(encode(result))<32*1024**2;path=OUT+f'/{ph}.json.gz';base.write(path,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={path:base.sha(path)},seconds=time.monotonic()-start,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
