"""Reconstruct exploratory reporting tables from anonymous development summaries."""
from pathlib import Path
import json,sys,math,random
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_calibration as c
from sheet_pair_layouts import OUT,PIN

def tables():
    b=c.benchmark()
    h=['# Supporting estimates for E2412','',
       'Log probabilities are in bits per predicted word, higher is better. Every column of scores weights each contributing sheet equally. Net compares the added model against disrupted identity. Drop range leaves one evaluation sheet out at a time. Resampling intervals and omissions hold the fits fixed. A dash indicates no reported interval. The second line rule is the single sensitivity. The common subset is a positional proxy. These estimates overlap.','']
    verdicts=[]
    for a in ('strict','local'):
        for w in c.READINGS:
            path=OUT/'development'/(a+'_'+w+'.json')
            r=json.loads(path.read_bytes())
            assert (r['arm'],r['w'],r['benchmark'],r['pin'])==(a,w,b,PIN)
            stats=r['support']
            v=stats['all']
            # Independent reconstruction from saved component totals, including
            # resampling via explicit uniform draws rather than choices().
            by=r['per_sheet']
            n=len(by)
            for k in ('gain','net','base','added','disrupted'):
                assert math.isclose(v[k],sum(rec[k]/rec['n'] for rec in by.values())/n,abs_tol=1e-12)
            for k,t in v['counts'].items():
                assert math.isclose(t,sum(rec.get(k,0) for rec in by.values()),abs_tol=1e-10)
            gen=random.Random('sheet-resampling-v1')
            vals=[(t['added']-t['base'])/t['n'] for h,t in sorted(by.items())]
            draws=sorted(sum(vals[int(gen.random()*n)] for _ in range(n))/n for _ in range(4000))
            assert all(math.isclose(v['fixed_fit_range'][i],draws[j],abs_tol=1.e-10)
                       for i,j in enumerate((100,3899)))
            assert all(min(t['shifts'])>0 and t['net_replaced']>0 for t in r['audit'].values())
            move=[v['shifts'] for v in r['audit'].values()]
            passed=c.positive(dict(model=stats,shifts=move),b)
            if a=='strict':
                verdicts.append(passed)
            h.extend(['## '+a+' '+w,'','|Events|Words|Sheets|Base|Added|Gain|Net|Drop range|95% fixed-fit range|',
                      '|---|---:|---:|---:|---:|---:|---:|---|---|'])
            keys=['all','train','validation','common','adjacent','other_recent','older','first','outside_recent']
            for k in keys+sorted(set(stats)-set(keys)):
                if k not in stats:
                    continue
                s=stats[k]
                def interval(field):
                    return ' to '.join(f'{num:.6f}' for num in s[field]) if field in s else '—'
                ns='|'.join(f'{s[key]:.6f}' for key in ('base','added','gain','net'))
                h.append(f"|{k}|{s['n']}|{s['sheets']}|{ns}|{interval('drop_one')}|{interval('fixed_fit_range')}|")
            h+=['','|Repeat|Possible|Observed|Base expects|Added expects|','|---|---:|---:|---:|---:|']
            rc=v['counts']
            for typ in ('immediate','interrupted'):
                n=v['n'] if typ=='immediate' else int(rc['eligible_interrupted'])
                h.append(f"|{typ}|{n}|{rc[typ]:.0f}|{rc['base_'+typ]:.2f}|{rc['added_'+typ]:.2f}|")
            shifts=[sum(x) for x in zip(*move)]
            diff=sum(q['net_replaced'] for q in r['audit'].values())
            h+=['',f'Across overlapping outer fits, {shifts[1]:,} of {shifts[0]:,} positions belonged to movable strata, {shifts[2]:,} changed identity and {diff:,} units of training count mass changed cells after cancellation.','']
            print(a,w,passed,shifts,diff)
            print(*(round(v[z],7) for z in ('base','added','gain','net')),v['fixed_fit_range'],v['drop_one'])
            print({k:round(stats[k]['gain'],6) for k in keys[1:] if k in stats})
            print({k:round(x,2) for k,x in rc.items()})
    print('primary joint rule',all(verdicts))
    data=('\n'.join(h)+'\n').encode()
    dest=OUT/'development.md'
    if dest.exists():
        assert dest.read_bytes()==data
    else:
        with dest.open('xb') as f:
            f.write(data)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit(2)
    tables()
