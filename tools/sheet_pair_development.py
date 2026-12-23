"""Exploratory E2412 only. No selectable database or addresses."""
from pathlib import Path
from dataclasses import replace
from collections import Counter
import json,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_input as intake
import sheet_pair_coverage as coverage
import sheet_pair_layouts as layouts
import sheet_pair_independent as independent
import sheet_pair_calibration as calibration
from sheet_pair_model import ABC
from sheet_pair_summary import report

need=intake.need
CASES=[(a,w) for a in ('strict','local') for w in ('IT','ZL')]


def check_projection(lines,design,a):
    seen=set()
    for x in lines:
        need(design[x.page]==(x.group,x.split,x.sheet,x.hand) and x.fold==a[x.sheet])
        need(x.w in ('IT','ZL') and x.kind in ('P0','P1') and x.loc.startswith(x.page+'.'))
        need((x.w,x.loc) not in seen)
        seen.add((x.w,x.loc))


def compute(lines,arm,w,expected,alphabet=ABC):
    bank=[x for x in lines if x.w==w]
    shared=coverage.paired(lines,arm)
    got=coverage.count(bank,arm,shared)
    need(got==expected)
    supports,by=independent.audit(bank,arm,alphabet)
    need(supports.total()==expected['all']['pairs'])
    result=report(bank,arm,shared,alphabet)
    independent.after(result,supports,by)
    result['audit']=by
    for name in ('all','train','validation'):
        v=result['support'][name]
        need(v['n']==got[name]['pairs'] and v['sheets']==got[name]['sheets'])
        need(v['counts']['new_spelling']==got[name]['unseen_target'])
    v=result['support']['common']
    need(v['n']==got['all']['common_pairs'] and v['sheets']==got['all']['common_sheets'])
    return result


def development():
    # Revalidate all completed controls and scale without opening other inputs.
    bench=calibration.benchmark()
    for t in calibration.SCALE+calibration.OTHER+calibration.SYNTH:
        calibration.load(t)
    design,a=coverage.plan()
    saved=layouts.read('coverage',layouts.PIN)
    spec=layouts.read('roster',saved['roster'])
    need({k:tuple(v) for k,v in spec['design'].items()}==design and spec['folds']==a)
    need({k:tuple(v) for k,v in spec['sources'].items()}==intake.VERSIONS)
    need(tuple(spec['snapshot_attributes'])==intake.ID and spec['split_sha256']==intake.gate.SOURCE_SHA256)
    need(spec['metadata']==intake.roster.META)
    prior=layouts.read('exposure',saved['exposure'])
    sec=layouts.sections()
    observed,rows=intake.read()
    need(observed==design)
    raw,exposure=coverage.project(rows,a)
    need(exposure==prior)
    del rows,exposure,prior
    lines=[replace(x,section=sec[x.page]) for x in raw]
    check_projection(lines,design,a)
    for arm,w in CASES:
        need(coverage.count([x for x in lines if x.w==w],arm,coverage.paired(lines,arm))==saved[arm][w])
    root=layouts.OUT/'development'
    root.mkdir(exist_ok=True)
    for arm,w in CASES:
        dest=root/(arm+'_'+w+'.json')
        if dest.exists():
            r=json.loads(dest.read_bytes())
            need((r['arm'],r['w'],r['pin'],r['benchmark'])==(arm,w,layouts.PIN,bench))
            continue
        start=time.process_time()
        result=compute(lines,arm,w,saved[arm][w])
        result.update(arm=arm,w=w,pin=layouts.PIN,benchmark=bench)
        tmp=dest.with_suffix('.part')
        with tmp.open('xb') as f:
            f.write((json.dumps(result,sort_keys=True,allow_nan=False)+'\n').encode())
        tmp.rename(dest)
        print(arm,w,'verified',round(time.process_time()-start,2),flush=True)


def check():
    from check_sheet_pair_model import fixture
    from sheet_pair_model import stream
    lines=[]
    for x in fixture():
        for w in ('IT','ZL'):
            loc=x.page+'.'+str(x.order)
            xs=x.slots
            if w=='ZL' and x.order==3:
                xs=(*xs[:3],None,*xs[4:])
            lines.append(replace(x,w=w,loc=loc,slots=xs,rule='uncertain' if None in xs else 'strict',
                                 split='validation' if x.fold==4 else 'train'))
    d={x.page:(x.group,x.split,x.sheet,x.hand) for x in lines}
    a={x.sheet:x.fold for x in lines}
    check_projection(lines,d,a)
    for arm,w in CASES:
        bank=[x for x in lines if x.w==w]
        expected=coverage.count(bank,arm,coverage.paired(lines,arm))
        result=compute(lines,arm,w,expected,'ab')
        n=140 if w=='IT' else (105 if arm=='strict' else 130)
        need(result['support']['all']['n']==n)
        need(result['support']['common']['n']==(105 if arm=='strict' else 130))
        need(any(v['net_replaced']>0 for v in result['audit'].values()))
        for i,(ctx,y,r) in enumerate(stream(bank,arm)):
            j=ctx.slot+1
            changed=r.slots[:j]+('bababab',)
            alternative=[replace(x,slots=changed) if x==r else x for x in bank]
            ctx2,_,_=next(t for t in stream(alternative,arm) if t[0].line==r.loc and t[0].slot==j-1)
            need(ctx2==ctx)
        try:
            compute(lines,arm,w,{},'ab')
        except ValueError:
            pass
        else:
            raise AssertionError
    for change in (dict(fold=8),dict(page=lines[-1].page),dict(loc=lines[2].loc)):
        try:
            check_projection([replace(lines[0],**change)]+lines[1:],d,a)
        except ValueError:
            pass
        else:
            raise AssertionError
    print('four mock projections, reassignment replay, history isolation, grouping, denominator and refusal tests passed')


if __name__=='__main__':
    if not __debug__ or not sys.flags.isolated or not sys.flags.no_site:
        raise SystemExit(2)
    if sys.argv[1:]==['check']:
        check()
    elif sys.argv[1:]==['explore']:
        development()
    else:
        raise SystemExit(2)
