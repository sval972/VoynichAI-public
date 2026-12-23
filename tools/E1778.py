"""Certify feasibility of common edit-link strengths from authored exact rates."""
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1777 as prior

base,page,encode = prior.base,prior.page,prior.encode
SOURCE = {'results/E1777/producer.json.gz':'ed6b3283bbfab7b574407a2e39af0869472007c32a4e08177a7b304f2549386e'}
OUT = 'results/E1778'
REG = 'data/metadata/E1778_registration.json'
PROTOCOL = 'experiments/E1778_SHARED_EDIT_LINK_RATE_FEASIBILITY_PROTOCOL.md'
CODE = 'tools/E1778.py'
FOLDS = 'data/metadata/E005_development_folds.json'
VIEWS = ('ZL_EVA','IT_EVA')
MARGINS = prior.MARGINS[:2]
CAP,GUARD = prior.CAP,prior.capacity.GUARD


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def verify(constraints,result):
    coefficients,rhs = zip(*constraints,strict=True)
    if result['feasible']:
        x = list(map(F,result['primal']))
        assert all(u>=0 for u in x) and all(dot(a,x)<=b for a,b in constraints)
    else:
        y = list(map(F,result['dual']))
        assert all(u>=0 for u in y) and dot(y,rhs)<0
        assert all(dot(y,tuple(col))>=0 for col in zip(*coefficients,strict=True))


def feasibility(constraints):
    n,m = len(constraints[0][0]),len(constraints)
    artificial = [i for i,(_,b) in enumerate(constraints) if b<0]
    extra = {i:n+m+j for j,i in enumerate(artificial)}
    size = n+m+len(artificial)
    costs = [0]*(n+m)+[-1]*len(artificial)
    zero = F(0)
    matrix,basic = [],[]
    for i,(row,rhs) in enumerate(constraints):
        assert len(row)==n
        sign = -1 if rhs<0 else 1
        new = [sign*F(x) for x in row]+[zero]*(size-n)+[abs(F(rhs))]
        new[n+i] = F(sign)
        k = extra.get(i,n+i)
        new[k] = F(1)
        matrix.append(new)
        basic.append(k)
    for steps in range(3000):
        costly = [(row,costs[k]) for row,k in zip(matrix,basic,strict=True) if costs[k]]
        reduced = [costs[j]-sum(c*row[j] for row,c in costly) for j in range(size)]
        j = next((j for j,v in enumerate(reduced) if v>0),None)
        if j is None:
            break
        candidates = [(row[-1]/row[j],k,i) for i,(row,k) in enumerate(zip(matrix,basic,strict=True)) if row[j]>0]
        assert candidates
        _,_,i = min(candidates)
        pivot = matrix[i]
        z = pivot[j]
        pivot = [v/z for v in pivot]
        matrix[i],basic[i] = pivot,j
        for k,row in enumerate(matrix):
            if k!=i and row[j]:
                scale = row[j]
                matrix[k] = [x-scale*y for x,y in zip(row,pivot,strict=True)]
    else:
        raise AssertionError('PHASE_ONE_PIVOT_CAP')
    objective = sum(c*row[-1] for row,c in costly)
    assert objective<=0
    if objective==0:
        x = [zero]*n
        for row,j in zip(matrix,basic,strict=True):
            if j<n:
                x[j] = row[-1]
        result = dict(feasible=True,primal=list(map(str,x)),pivots=steps)
    else:
        dual = [-reduced[n+i] for i in range(m)]
        scale = sum(dual)
        assert scale>0 and dot(dual,[b for _,b in constraints])==objective
        result = dict(feasible=False,dual=[str(x/scale) for x in dual],pivots=steps)
    verify(constraints,result)
    return result


def decode_source(payload,folds,owned):
    assert payload['outcome']==('OWNED' if owned else 'UNRESOLVED')
    assert set(payload['views'])==set(VIEWS)
    parameters = payload['parameters']
    assert set(parameters)==set(map(str,range(5))) and all(z['support'] for z in parameters.values())
    out = {}
    for v in VIEWS:
        view = payload['views'][v]
        assert view['support'] and view['groups']==len(view['ledger'])>=20
        assert owned or view['groups']==41
        out[v] = {}
        for g,r in sorted(view['ledger'].items()):
            k = folds[g]
            mode = parameters[str(k)]['weights']
            pure_x = F(mode['EXACT'][0])
            pure_e = F(mode['EDIT'][1])
            assert pure_x>0 and pure_e>0 and F(mode['EXACT'][1])==F(mode['EDIT'][0])==0
            wx,we = map(F,mode['MIX'])
            assert min(wx,we)>=0 and wx+we<=CAP
            n,h,e = r['counts'][:3]
            obs = tuple(map(F,r['observed'][:2]))
            assert obs==(F(h,n),F(e,n))
            a,b,c,d = [tuple(map(F,q[:2])) for q in r['predicted']]
            assert all(0<=z<=1 for q in (a,b,c,d) for z in q)
            x,y = [tuple((j-i)/w for i,j in zip(a,q,strict=True)) for q,w in ((b,pure_x),(c,pure_e))]
            assert tuple(i+wx*j+we*l for i,j,l in zip(a,x,y,strict=True))==d
            out[v][g] = dict(fold=k,counts=(n,h,e),observed=obs,base=a,x=x,y=y,
                             mix_gap=tuple(i-j for i,j in zip(obs,d,strict=True)))
        n = len(out[v])
        for k,event in enumerate(('EXACT','EDIT')):
            values = [z['mix_gap'][k] for z in out[v].values()]
            total = sum(values)
            de = [(total-z)/(n-1) for z in values]
            q = view['rates']['MIX'][event]
            assert total/n==F(q['gap']) and [min(de),max(de)]==list(map(F,q['deletions']))
    assert {g:(r['fold'],r['counts'],r['observed']) for g,r in out[VIEWS[0]].items()}=={
            g:(r['fold'],r['counts'],r['observed']) for g,r in out[VIEWS[1]].items()}
    return out


def constraint_rows(data,selected,omit):
    zero = F(0)
    constraints = []
    for k in range(5):
        row = [zero]*10
        row[2*k:2*k+2] = (F(1),F(1))
        constraints.append((f'fold{k}_sum',row,CAP,False))
    for v in selected:
        rows = [r for g,r in data[v].items() if g!=omit]
        n = len(rows)
        for i,event in enumerate(('EXACT','EDIT')):
            target = sum(r['observed'][i]-r['base'][i] for r in rows)/n
            row = [zero]*10
            for r in rows:
                k = 2*r['fold']
                row[k] += r['x'][i]/n
                row[k+1] += r['y'][i]/n
            constraints.append((v+'_'+event+'_upper',row,target+MARGINS[i],True))
            constraints.append((v+'_'+event+'_lower',[-x for x in row],-target+MARGINS[i],True))
    return constraints


def assess(data, selected, omit, audit):
    rows = constraint_rows(data,selected,omit)
    def bounds(guard):
        return [(a,b+guard if band else b) for _,a,b,band in rows]
    constraints = bounds(F(0))
    p = feasibility(constraints)
    # Capacity is monotone in the margins, so only the adverse guard needs a solve.
    check = bounds(-GUARD if p['feasible'] else GUARD)
    g = feasibility(check)
    if audit:
        verify(constraints,p)
        verify(check,g)
    return p | dict(stable=p['feasible']==g['feasible'],guard_pivots=g['pivots'],
                    constraints=[name for name,*_ in rows])


def evaluate(raw,folds,audit,budget,checkpoint,owned):
    payload = json.loads(raw)
    data = decode_source(payload,folds,owned)
    panels = {}
    for omit in (None,*data[VIEWS[0]]):
        budget()
        r = {'COMMON':assess(data,VIEWS,omit,audit)}
        r.update({v:assess(data,(v,),omit,audit) for v in VIEWS})
        panels[omit or 'FULL'] = r
        checkpoint(dict(panel=omit or 'FULL',feasible={k:v['feasible'] for k,v in r.items()}))
    result = 'UNRESOLVED'
    if all(z['stable'] for p in panels.values() for z in p.values()):
        if all(r['COMMON']['feasible'] for r in panels.values()):
            result = 'COMMON_CAPACITY'
        elif all(not r['COMMON']['feasible'] and all(r[v]['feasible'] for v in VIEWS) for r in panels.values()):
            result = 'ROBUST_SHARED_STRENGTH_OBSTRUCTION'
    summary = {v:dict(groups=len(rows),counts=[sum(r['counts'][i] for r in rows.values()) for i in range(3)],
                      rate=[str(sum(r['observed'][i] for r in rows.values())/len(rows)) for i in (0,1)])
               for v,rows in data.items()}
    ledger = {v:{g:r | {k:list(map(str,r[k])) for k in ('observed','base','x','y','mix_gap')} for g,r in rows.items()}
              for v,rows in data.items()}
    return dict(outcome=result,decision=dict(status=result),views=summary,panels=panels,ledger=ledger)


def qualify():
    feasible = [([F(1),F(1)],F(1)),([-F(1),F(0)],-F(1,4)),([F(0),-F(1)],-F(1,2))]
    impossible = feasible+[([F(1),F(0)],F(1,8))]
    assert feasibility(feasible)['feasible']
    assert not feasibility(impossible)['feasible']
    assert not feasibility([([F(0)],-F(1))])['feasible']
    assert feasibility([([F(1)],F(0))])['feasible']


def fixture():
    folds = {f'g{i:02}':i%5 for i in range(25)}
    p = dict(support=True,weights=dict(EXACT=['1/4','0'],EDIT=['0','1/4'],MIX=['1/8','1/8']))
    views = {}
    for v,e in zip(VIEWS,(F(1,10),F(7,50)),strict=True):
        baseline = (F(2,25),e)
        p_x = (baseline[0]+F(1,20),e)
        p_e = (baseline[0],e+F(1,20))
        p_mix = (baseline[0]+F(1,40),e+F(1,40))
        observed = (F(1,10),F(3,20))
        rows = {g:dict(counts=[1000,100,150],observed=list(map(str,observed)),
                       predicted=[list(map(str,x)) for x in (baseline,p_x,p_e,p_mix)]) for g in folds}
        rates = {k:dict(gap=str(d),deletions=[str(d)]*2)
                 for k,d in zip(('EXACT','EDIT'),(a-b for a,b in zip(observed,p_mix,strict=True)),strict=True)}
        views[v] = dict(support=True,groups=len(rows),ledger=rows,rates=dict(MIX=rates))
    return dict(outcome='OWNED',parameters={str(i):p for i in range(5)},views=views),folds


def read(path,digest):
    data = (ROOT/path).read_bytes()
    assert len(data)<16*1024**2 and sha256(data).hexdigest()==digest
    with gzip.GzipFile(fileobj=BytesIO(data)) as f:
        raw = f.read(16*1024**2+1)
    assert len(raw)<=16*1024**2
    return raw


def run_once(path,digest,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest,role='AUTHORED_EXACT_RATES'))
            consumed.append(path)
            result = evaluate(read(path,digest),folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    record,folds = fixture()
    path = out+'/invented_rates.json.gz'
    with gzip.open(ROOT/path,'xb') as f:
        f.write(encode(record))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS' and receipt['outcome']=='ROBUST_SHARED_STRENGTH_OBSTRUCTION'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact feasible and Farkas witnesses','all original inequalities independently verified',
                'authored MIX gap and deletion reproduction','full invented common and separate audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    folds = base.load(FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
