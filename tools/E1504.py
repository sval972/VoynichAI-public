"""Current conditional on each line's word bags, endpoints and complete lengths."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
from tools import E1504_math as core
base,archive,encode=prior.base,prior.archive,prior.encode
OUT,REG='results/E1504','data/metadata/E1504_registration.json'
PROTOCOL='experiments/E1504_BODY_ORDER_CURRENT_PROTOCOL.md'


def sources():return {ph:{p:h for p,h in paths.items() if p.endswith('frame.json.gz')} for ph,paths in prior.prior.sources().items()}


def prepare(frame,split,folds,audit):
    checked=base.validate_frame(frame,split,folds,base.ALPHABET);words=sorted({w for r in frame for w in r['line'].split(' ')[1:]});index={w:i for i,w in enumerate(words)}
    flags=[int(w[0]=='q')+2*int(w[-1]=='y') for w in words] if audit else [int(w.startswith('q'))+2*int(w.endswith('y')) for w in words]
    features=[dict(word_digest=sha256(w.encode()).hexdigest(),length=len(w),flags=s) for w,s in zip(words,flags,strict=True)]
    rows=[]
    for r in sorted(frame,key=lambda r:r['source_index']):
        tail=r['line'].split(' ')[1:]
        rows.append({k:r[k] for k in ('source_index','locus','page','group','fold')}|
            dict(states=[index[w] for w in tail],lengths=list(map(len,tail)),tail_digest=sha256(encode(tail)).hexdigest()))
    support=core.support(rows,flags,audit);support.update(lines=checked['lines'],groups=checked['groups'],tail_words=sum(len(r['states']) for r in rows),word_types=len(words))
    support['passes']=support['opportunities']>=100 and support['opportunity_groups']>=20 and support['mobile_lines']>=30 and support['mobile_groups']>=10
    return dict(rows=rows,flags=flags,features=features,support=support)


def evaluate(read,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        ready[v]=prepare(read(f'results/E1165/v1/{v}/frame.json.gz'),split,folds,audit);budget();checkpoint(dict(view=v,support=ready[v]['support']))
    assert [(d['support']['lines'],d['support']['tail_words'],d['support']['groups']) for d in ready.values()]==[(682,5000,43),(1575,12676,45)]
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_BODY_SUPPORT',views={v:dict(rows=d['rows'],features=d['features'],support=d['support']) for v,d in ready.items()})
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
        sampler=base.reference_bootstrap if audit else base.bootstrap;bootstrap=sampler(data,1504000+10000*vi);references=[]
        for draw in range(199):
            budget();seed=1504000+10000*vi+draw;states=core.draw(rows,seed,audit)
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
    def qualifies(sign):
        for d in views.values():
            s=d['delta_bootstrap']['summary'];r=d['reference_summary']
            if sign==1:
                if not (s['mean']>5 and s['low']>0 and r['at_least_original']==0):return False
            elif not (s['mean']< -5 and s['high']<0 and r['at_most_original']==0):return False
        return True
    small=all(d['delta_bootstrap']['summary']['low']>=-5 and d['delta_bootstrap']['summary']['high']<=5 for d in views.values())
    return dict(outcome='BODY_ORDER_EXCESS' if qualifies(1) else 'BODY_ORDER_REVERSE' if qualifies(-1) else 'SMALL_BODY_RESIDUAL' if small else 'UNRESOLVED',views=views)


def selfcheck(audit):
    checks=core.selfcheck(audit)
    frame=[dict(source_index=0,locus='f8r.1',page='f8r',group='owned',fold=0,line='o aa ay qy ad',K=5,glyphs=9)]
    split={'owned':dict(split='train',pages=['f8r'])};folds={'owned':0};d=prepare(frame,split,folds,audit)
    assert d['support']['tail_words']==4 and d['support']['mobile_lines']==1 and not d['support']['passes']
    assert len(d['features'])==4 and all(f['word_digest']!=sha256(b'o').hexdigest() for f in d['features'])
    try:base.validate_frame([dict(frame[0],analysis_role='val')],split,folds,base.ALPHABET)
    except AssertionError:pass
    else:raise AssertionError('protected role refused')
    return checks|dict(actual_first_MS_word_omitted=True,original_population_retained=True,protected_role_refused=True,support_gate=True)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': body-order scientific checks pass; no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1504.py','tools/E1504_math.py',PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{phase}_started.json',dict(sources=allowed,freeze_commit=freeze))
    start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<120
    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();consumed.append(path)
                if path.endswith('.gz'):raw=archive.read_once(path,allowed[path],cap=4*1024**2)
                else:
                    raw=(ROOT/path).read_bytes();assert len(raw)<8*1024**2 and sha256(raw).hexdigest()==allowed[path]
                return json.loads(raw)
            def checkpoint(row):
                progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            path=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json')
            assert receipt['freeze_commit']==freeze and receipt['outputs']=={path:base.sha(path)}
            maximum=prior.strict_compare(result,base.readgz(path))
        raw=encode(result);assert len(raw)<64*1024**2
        output=OUT+f'/{phase}.json.gz';base.write(output,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],winner=result.get('winner'),freeze_commit=freeze,
            sources_consumed=consumed,outputs={output:base.sha(output)},archive_bytes=len(raw),seconds=time.monotonic()-start,maximum_audit_delta=maximum)
        base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
