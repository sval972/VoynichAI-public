"""Read completed anonymous receipts only. No models or source access."""
import json,sys
from statistics import mean
from math import isclose
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_calibration as c


def present(r):
    a=r['model']['all']
    o=r['model']['outside_recent']
    for v in r['model'].values():
        assert isclose(v['added']-v['base'],v['gain'],abs_tol=1e-10)
        assert isclose(v['added']-v['disrupted'],v['net'],abs_tol=1e-10)
    n,m,k=map(sum,zip(*r['shifts']))
    assert n==4*a['n'] and n>=m>=k and 0<=a['counts']['immediate']<=a['n']
    return [a['gain'],a['net'],o['gain'],min(a['drop_one']),*a['fixed_fit_range']],(n,m,k)


def direct(r,limit):
    s=r['model']
    a=s['all']
    o=s['outside_recent']
    return (a['added']-a['base']>=limit and min(a['drop_one'])>0 and a['added']>a['disrupted']
            and o['added']>o['base'] and min(z[2] for z in r['shifts'])>0)


def main():
    assert __debug__
    expect=set(c.SCALE+c.OTHER+c.SYNTH)
    assert {p.stem for p in c.ROOT.iterdir()}==expect|{'benchmark'}
    items={name:c.load(name) for name in expect}
    b=c.benchmark()
    assert isclose(b,min(items[k]['model']['all']['added']-items[k]['model']['all']['base']
                       for k in c.SCALE)/2,abs_tol=1e-11)
    for r in items.values():
        present(r)
        assert direct(r,b)==c.positive(r,b)
    h=['# E2412 calibration tables','',
       'The [frozen comparison](../../experiments/E2412_CALIBRATION.md) set the benchmark at %.9f bits from plain Latin. Each line is one mask on a work. Variants share their source and do not increase the independent sample size.'%b,'',
       'Gain is added minus base, net is added minus disrupted, outside excludes recent exact returns, worst drops one assessment sheet. Fixed-fit central 95% intervals resample sheets. The last three columns count overlapping fitting positions, movable positions and actual changes.','',
       '|Work, mask, treatment|Gain|Net|Outside|Worst|Low|High|Meets rule|Fitting|Movable|Changed|',
       '|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|']
    for k in c.SCALE+c.OTHER:
        r=items[k]
        v,sh=present(r)
        h.append('|'+k+'|'+'|'.join(f'{x:.5f}' for x in v)+'|'+('yes' if direct(r,b) else 'no')+
                 '|'+'|'.join(map(str,sh))+'|')
    h+=['','## Independent seeds','',
        'A linked draw is an intentionally large effect. Layouts are paired by draw. Wilson intervals describe uncertainty over seeds of this generator only.','',
        '|Family|Mask|Positive / 20|95% interval|Average gain|Range|','|---|---|---:|---|---:|---|']
    for t in ('repeat','link'):
        for i in range(20):
            for w in c.READINGS:
                assert items[f'{t}-{w}-{i}']['seed']==24121000+100*int(t=='link')+i
        for target in ('IT','ZL','joint'):
            names=c.READINGS if target=='joint' else (target,)
            runs=[[items[f'{t}-{w}-{i}'] for w in names] for i in range(20)]
            k=sum(all(direct(r,b) for r in pair) for pair in runs)
            lo,hi=c.interval(k,20)
            stats='—|—'
            if target!='joint':
                gains=[a[0]['model']['all']['gain'] for a in runs]
                stats=f'{mean(gains):.6f}|{min(gains):.6f} to {max(gains):.6f}'
            h.append(f'|{t}|{target}|{k}|{lo:.1%} to {hi:.1%}|{stats}|')
    out=c.ROOT.parent/'calibration.md'
    data=('\n'.join(h)+'\n').encode()
    if out.exists():
        assert out.read_bytes()==data
    else:
        with out.open('xb') as f:
            f.write(data)
    print('verified',len(items),'cases')
    print(*h[-6:],sep='\n')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit(2)
    main()
