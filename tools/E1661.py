"""Test a necessary residual inequality for mixtures of adjacency odds."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import fsum, log, log1p
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1659 as prior

stretch, base = prior.stretch, prior.base
OUT = 'results/E1661'
REG = 'data/metadata/E1661_registration.json'
PROTOCOL = 'experiments/E1661_ADJACENCY_MIXTURE_PROTOCOL.md'
CODE = 'tools/E1661.py'
ANCHORS = tuple(Fraction(n) for n in ('1/8','1/4','1/2'))
LAMBDAS = (.05,.2,.5)


def residual(length,count,anchor,audit):
    m = stretch.multiplicity(length,count)
    assert len(m)>=3
    if audit:
        zero = sum((r-2)*m[r]*anchor**(r-1) for r in m if r>=3)/m[1]
        one = -sum((r-1)*m[r]*anchor**(r-2) for r in m if r>=3)/m[2]
    else:
        h = sum(m[r]*anchor**(r-1) for r in m if r>=3)
        derivative = sum((r-1)*m[r]*anchor**(r-2) for r in m if r>=3)
        zero = (anchor*derivative-h)/m[1]
        one = -derivative/m[2]
    assert zero>0 and one<0
    scale = max(zero,Fraction(1))
    return zero/scale,one/scale,1/scale


def summarize(words,audit,view_index,budget,limits):
    cells = defaultdict(Counter)
    for w in words:
        length,count,runs = (w[k] for k in ('length','occupied','stretches'))
        if min(count,length-count+1)>=3:
            cells[w['group'],length,count][min(runs,3)-1] += 1
    support = dict(groups=len({g for g,_,_ in cells}),words=sum(c.total() for c in cells.values()))
    result = dict(support=support,counts=[[list(k),dict(v)] for k,v in sorted(cells.items())],
                  totals=dict(sum(cells.values(),Counter())))
    if support['words']<limits[0] or support['groups']<limits[1]:
        return result
    coefficients = {}
    for _,length,count in sorted(cells):
        if (length,count) not in coefficients:
            budget()
            coefficients[length,count] = [residual(length,count,a,audit) for a in ANCHORS]
    logs = {f'{anchor},{lam}':[] for anchor,lam in product(ANCHORS,LAMBDAS)}
    by_group = defaultdict(lambda:[0,[]])
    for (group,length,count),row in sorted(cells.items()):
        values = coefficients[length,count]
        item = by_group[group]
        item[0] += row.total()
        item[1].extend(n*float(values[1][j])*1000 for j,n in row.items())
        for anchor,values_at_anchor in zip(ANCHORS,values,strict=True):
            for lam in LAMBDAS:
                logs[f'{anchor},{lam}'].extend(n*log1p(-lam*float(values_at_anchor[j])) for j,n in row.items())
    log_terms = {k:fsum(x) for k,x in logs.items()}
    combined = (stretch.logsum(list(log_terms.values()),audit)-log(len(log_terms)))/stretch.LN2
    boot = base.reference_bootstrap if audit else base.bootstrap
    groups = [dict(group=g,glyphs=n,gain_bits=fsum(scores)) for g,(n,scores) in sorted(by_group.items())]
    return result | dict(residual=boot(groups,1661000+view_index),average_factor_log2=combined,
       factor_log2={k:x/stretch.LN2 for k,x in log_terms.items()},
       coefficients=[[list(k),[[str(x) for x in row] for row in v]] for k,v in sorted(coefficients.items())])


def evaluate(payload,audit,budget,checkpoint,limits=(200,15)):
    assert payload['outcome']=='STRETCH_TAIL_CHAIN' and set(payload['views'])==set(prior.VIEWS)
    views = {}
    for i,v in enumerate(prior.VIEWS):
        budget()
        words,_ = prior.frame(payload['views'][v])
        row = summarize(words,audit,i,budget,limits)
        checkpoint(dict(view=v,support=row['support'],totals=row['totals']))
        views[v] = row
    if any('residual' not in r for r in views.values()):
        outcome = 'UNASSESSABLE_MIXTURE_GEOMETRY_SUPPORT'
    elif all(r['average_factor_log2']>=log(40,2) and r['residual']['summary']['high']<-1e-10 for r in views.values()):
        outcome = 'JOINT_MIXTURE_SHORTAGE'
    else:
        outcome = 'UNRESOLVED_MIXTURE_SHORTAGE'
    return dict(outcome=outcome,views=views)


def run_once(path,digest,out,audit,freeze):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze))
    def budget():
        nonlocal peak
        peak = max(peak,stretch.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(stretch.encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            payload = json.loads(prior.common.historical.historical.read(path,digest))
            result = evaluate(payload,audit,budget,checkpoint)
        budget()
        return stretch.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify_residual():
    odds = tuple(Fraction(x) for x in (0,'1/9','1/4','3/7',2,11))
    for length in range(5,10):
        frame = defaultdict(list)
        for binary in product('ai',repeat=length):
            _,count,runs = stretch.observed(''.join(binary),True)
            if min(count,length-count+1)>=3:
                frame[count].append(runs-1)
        for count,masks in frame.items():
            for anchor in ANCHORS:
                z = residual(length,count,anchor,False)
                assert z==residual(length,count,anchor,True) and max(z)==1
                for x in odds + (anchor,):
                    numerator = sum(z[min(j,2)]*x**j for j in masks)
                    assert numerator>=0 and (numerator==0)==(x==anchor)
                assert z[2]>0
    assert all(x==y for x,y in zip(residual(256,128,ANCHORS[1],False),residual(256,128,ANCHORS[1],True),strict=True))


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify_residual()
    payload = dict(outcome='STRETCH_TAIL_CHAIN',views={v:prior.fixture(n) for v,n in zip(prior.VIEWS,(5000,12676),strict=True)})
    path = out+'/invented.json.gz'
    base.write(path,payload,True)
    digest = base.sha(path)
    refused = evaluate(payload,False,lambda:None,lambda _:None,(999999,15))
    assert refused['outcome']=='UNASSESSABLE_MIXTURE_GEOMETRY_SUPPORT'
    for audit in (False,True):
        receipt = run_once(path,digest,out,audit,'0'*40)
    assert receipt['status']=='AUDIT_PASS' and receipt['outcome']=='JOINT_MIXTURE_SHORTAGE'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact coefficients two ways','exhaustive masks and sampled exact odds','zero at tangent',
                '256-position geometry','support refusal','17,676 rows','actual gzip','complete shortage audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==prior.SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    print(json.dumps(run_once(*next(iter(prior.SOURCES[phase].items())),OUT,audit,freeze)))


if __name__=='__main__':
    main()
